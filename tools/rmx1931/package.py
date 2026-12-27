#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a local diagnostic/rollback pair for the saved RMX1931 boot v1 image."""
import argparse
import gzip
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
OUT = WORKSPACE / "kernel-out"
TEMPLATE = OUT / "rmx1931_reference/crdroid-2026-12-24/boot.img"
BACKUP = OUT / "rmx1931_reference/crdroid-magisk-2026-12-27"
DEST = OUT / "rmx1931-6.18-diagnostic/magisk-1c86cd5d3b35"
ORIGINAL = "1c86cd5d3b35482f11d41cf37c376a7abffdc50f91c8239e95b7b9168df17582"
TEMPLATE_SHA256 = "dd79e7f26e0770963636989c0cdc3d5897812392d0ea8b9e5b98a6cc845e305d"
DTBO = "448037b45ba23a596062c14f3d1a6137097a594dcc7c44ccfc35c3a0681ce6cd"
BASE_DTB = "bb19e1c56a4a96ab49c7b4c5b14524bdbc17c867e8200e7d9a339813cde08e3b"
BUSYBOX = "66436dc1e97d22886ed2d35bd69a9cb82bb0fdba4e4267c5184cee1d39a2f5f4"
PAGE = 4096


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, msg):
    if not condition:
        raise SystemExit(msg)


def build_helper(path):
    libs = WORKSPACE / "toolchain/rootfs/usr/lib"
    llvm = libs / "llvm-17/bin"
    env = dict(os.environ)
    env["LD_LIBRARY_PATH"] = (
        f"{libs}/x86_64-linux-gnu:{libs}/llvm-17/lib"
        + (f":{env['LD_LIBRARY_PATH']}" if env.get("LD_LIBRARY_PATH") else "")
    )
    subprocess.run([
        llvm / "clang", "--target=aarch64-linux-gnu", "-nostdlib", "-static",
        "-ffreestanding", "-fno-stack-protector", "-fno-pie", "-Os",
        "-Wall", "-Werror", f"--ld-path={llvm / 'ld.lld'}",
        "-Wl,-e,_start", HERE / "recovery.c", "-o", path,
    ], env=env, check=True)
    helper = path.read_bytes()
    require(helper[:5] == b"\x7fELF\x02" and helper[18:20] == b"\xb7\x00",
            "Expected a 64-bit ARM recovery helper")


def ramdisk(build, display, helper, ufs_read, early=False):
    bb = OUT / "rmx1931-android17-ufs-test-installer/tools/busybox"
    require(digest(bb.read_bytes()) == BUSYBOX, "Unexpected BusyBox")
    spec = [f"dir /{d} 0755 0 0" for d in ("bin", "dev", "proc", "sys", "config")]
    spec += [
        f"file /bin/recovery {helper} 0700 0 0",
        f"file /return-recovery {HERE / 'return-recovery'} 0700 0 0",
        "nod /dev/console 0600 0 0 c 5 1",
        "nod /dev/null 0666 0 0 c 1 3",
        f"file /bin/busybox {bb} 0755 0 0",
        f"file /init {HERE / 'init'} 0755 0 0",
    ]
    if display:
        spec.append(f"file /display-init {HERE / 'display-init'} 0755 0 0")
    if early:
        spec.append(f"file /early-read {HERE / 'early-read'} 0700 0 0")
    if ufs_read:
        spec.append(f"file /ufs-read {HERE / ufs_read} 0700 0 0")
    archive = subprocess.run([build / "usr/gen_init_cpio", "-"],
                             input=("\n".join(spec) + "\n").encode(),
                             stdout=subprocess.PIPE, check=True).stdout
    return gzip.compress(archive, mtime=0)


def padded(data):
    return data + bytes(-len(data) % PAGE)


def make_boot(original, kernel, initrd, extra_cmdline=b""):
    # The SHA-256 pin fixes the header revision, offsets and descriptor layout.
    header = bytearray(original[:PAGE])
    require(header[:8] == b"ANDROID!" and
            struct.unpack_from("<II", header, 36) == (PAGE, 1) and
            struct.unpack_from("<I", header, 24)[0] == 0 and
            struct.unpack_from("<I", header, 1632)[0] == 0,
            "Expected boot v1 without second stage or recovery DTBO")
    size = struct.unpack_from("<I", header, 8)[0]
    member = zlib.decompressobj(31)
    member.decompress(original[PAGE:PAGE+size])
    base = member.unused_data
    require(member.eof and digest(base) == BASE_DTB,
            "Vendor base DTB mismatch")
    kernel += base
    struct.pack_into("<I", header, 8, len(kernel))
    struct.pack_into("<I", header, 16, len(initrd))
    # Keep the existing hardware identifiers. Enable console logging to ramoops.
    cmdline = header[64:576].split(b"\0", 1)[0]
    cmdline += b" loglevel=7 printk.time=1 log_buf_len=8M" + extra_cmdline
    require(len(cmdline) < 512, "Boot command line too long")
    header[64:576] = cmdline.ljust(512, b"\0")
    image_id = hashlib.sha1()
    for section in (kernel, initrd, b"", b""):
        image_id.update(section)
        image_id.update(struct.pack("<I", len(section)))
    header[576:608] = image_id.digest().ljust(32, b"\0")
    payload = header + padded(kernel) + padded(initrd)

    # Original AVB algorithm NONE, one salted SHA-256 boot hash descriptor
    # and two existing OS properties. Flags and rollback fields stay intact.
    footer = bytearray(original[-64:])
    old_size, offset, length = struct.unpack_from(">QQQ", footer, 12)
    vb = bytearray(original[offset:offset+length])
    require(footer[:4] == b"AVBf" and old_size == offset and length == 704 and
            vb[:4] == b"AVB0" and struct.unpack_from(">QQI", vb, 12) == (0, 448, 0),
            "Unsupported AVB layout")
    desc = 256
    require(struct.unpack_from(">QQ", vb, desc) == (2, 184) and
            vb[desc+24:desc+31] == b"sha256\0" and
            struct.unpack_from(">III", vb, desc+56) == (4, 32, 32) and
            vb[desc+132:desc+136] == b"boot", "Unsupported AVB boot descriptor")
    salt = vb[desc+136:desc+168]
    struct.pack_into(">Q", vb, desc+16, len(payload))
    vb[desc+168:desc+200] = hashlib.sha256(salt + payload).digest()
    struct.pack_into(">QQ", footer, 12, len(payload), len(payload))
    require(len(payload) + len(padded(vb)) + PAGE <= len(original), "Boot overflow")
    return (payload + padded(vb)).ljust(len(original) - len(footer), b"\0") + footer


def package(folder, name, title, result, before, image):
    script = (HERE / "update-binary.in").read_text()
    for key, value in {"TITLE": title, "RESULT": result, "BEFORE": before,
                       "AFTER": digest(image), "DTBO": DTBO}.items():
        script = script.replace(f"@{key}@", value)
    path = folder / name
    prefix = "META-INF/com/google/android/"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        installer = zipfile.ZipInfo(prefix + "update-binary")
        installer.external_attr = 0o100755 << 16
        z.writestr(installer, script)
        z.writestr(prefix + "updater-script", "# Installation handled by update-binary\n")
        z.writestr("boot.img", image)
        z.writestr("README.txt", f"{title}\n{result}\n\n" + (HERE / "README.md").read_text())
    return f"{digest(path.read_bytes())}  {name}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--display", action="store_true")
    parser.add_argument("--early-read", action="store_true")
    probes = parser.add_mutually_exclusive_group()
    probes.add_argument("--ufs-read", dest="probe", action="store_const", const="ufs-read")
    probes.add_argument("--vendor-read", dest="probe", action="store_const", const="vendor-read")
    args = parser.parse_args()
    display = args.display
    require(not args.early_read or display, "Early read requires --display")
    require(not (display and args.probe), "Use the storage build for read testing")
    build = OUT / ("android17-display" if display else "android17-storage")
    original = (BACKUP / "boot.img").read_bytes()
    require(digest(original) == ORIGINAL and digest((BACKUP / "dtbo.img").read_bytes()) == DTBO,
            "Backup does not match the known working pair")
    config = (build / ".config").read_text().splitlines()
    for setting in ("CONFIG_POWER_RESET_QCOM_PON=y", "CONFIG_REBOOT_MODE=y"):
        require(setting in config, f"Missing {setting}")
    for fragment in (HERE.parents[1] / "arch/arm64/configs").glob("rmx1931_*.fragment"):
        for line in fragment.read_text().splitlines():
            if line.startswith("CONFIG_"):
                require(line in config, f"Missing setting {line}")
    if display:
        for line in (HERE / "display.fragment").read_text().splitlines():
            if line.startswith(("CONFIG_", "# CONFIG_")):
                require(line in config, f"Missing display setting {line}")
    arm = build / "arch/arm64"
    kernel = (arm / "boot/Image.gz").read_bytes()
    raw = gzip.decompress(kernel)
    dtb = "rmx1931-display.dtb" if display else "rmx1931-board.dtb"
    board = (arm / "kernel" / dtb).read_bytes()
    if display:
        require(b"samsung,sofef03f-m" in board and b"rmx1931-panel" in raw,
                "Missing panel or backlight")
    require(raw[56:60] == b"ARM\x64" and board.startswith(b"\xd0\x0d\xfe\xed") and board in raw,
            "Expected ARM64 kernel with embedded RMX1931 tree")
    tree = subprocess.check_output(
        ["dtc", "-q", "-q", "-I", "dtb", "-O", "dts"], input=board
    ).decode()
    pon = tree.split("pon@800 {", 1)[-1].split("}", 1)[0]
    require('compatible = "qcom,pm8998-pon"' in pon and
            "mode-recovery = <0x01>;" in pon, "Missing PM8150 recovery mode")
    with tempfile.TemporaryDirectory() as tmp:
        helper = Path(tmp) / "recovery"
        build_helper(helper)
        initrd = ramdisk(build, display, helper, args.probe, args.early_read)
    # Keep the diagnostic independent of Magisk; restore the rooted bytes verbatim.
    template = TEMPLATE.read_bytes()
    require(digest(template) == TEMPLATE_SHA256, "Unexpected crDroid template")
    extra = b" msm.rmx_early_read=1" if args.early_read else b""
    if args.early_read:
        require(b"rmx_early_read" in raw and b"DSI_RAILS" in raw and
                b"DSI_LANE_SAMPLE" in raw, "Rebuild the instrumented kernel")
    image = make_boot(template, kernel, initrd, extra)
    folder = DEST / digest(image)[:12]
    require(not folder.exists(), f"Keep existing pair intact: {folder}")
    folder.mkdir(parents=True)
    (folder / "Image.gz").write_bytes(kernel)
    (folder / "rmx1931-board.dtb").write_bytes(board)
    (folder / "initramfs.cpio.gz").write_bytes(initrd)
    (folder / "boot-diagnostic.img").write_bytes(image)
    (folder / "config").write_bytes((build / ".config").read_bytes())
    sums = [
        package(folder, "RMX1931-RESTORE-4.14.zip", "Restore Magisk-rooted RMX1931 boot",
                "Magisk boot restored byte-for-byte. Reboot System for Android 14.", digest(image), original),
        package(folder, "RMX1931-DIAG-6.18.zip", "RMX1931 Linux 6.18 diagnostic only",
                "Automatic TWRP return after 90 seconds. Restore 4.14 before rebooting System.",
                ORIGINAL, image),
        f"{digest(image)}  boot-diagnostic.img",
        f"{digest(initrd)}  initramfs.cpio.gz",
        f"{digest(kernel)}  Image.gz",
        f"{digest(board)}  rmx1931-board.dtb",
        f"{digest((folder / 'config').read_bytes())}  config",
    ]
    (folder / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(folder, *sums, sep="\n")


if __name__ == "__main__":
    main()
