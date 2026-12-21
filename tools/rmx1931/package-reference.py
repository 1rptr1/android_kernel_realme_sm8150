#!/usr/bin/env python3
"""Package the read-only 4.14 reference with its original Android ramdisk."""
import gzip
import struct
import zipfile

import package as common


def main():
    original = (common.BACKUP / "boot.img").read_bytes()
    common.require(common.digest(original) == common.ORIGINAL, "Original boot mismatch")
    build = common.OUT / "hyperteam-348-running-config"
    kernel = (build / "arch/arm64/boot/Image.gz").read_bytes()
    raw = gzip.decompress(kernel)
    common.require(raw[56:60] == b"ARM\x64" and b"DSI_COLD stage=" in raw
                   and b"DSI_PACKET_WRITE slot=" in raw
                   and b"DSI_LINK ns=" in raw,
                   "Missing ARM64 stage/packet/PHY reference trace")
    ksize = struct.unpack_from("<I", original, 8)[0]
    rsize = struct.unpack_from("<I", original, 16)[0]
    offset = common.PAGE + ((ksize + common.PAGE - 1) // common.PAGE) * common.PAGE
    ramdisk = original[offset:offset + rsize]
    common.require(len(ramdisk) == rsize and rsize > 0, "Missing original ramdisk")
    image = common.make_boot(original, kernel, ramdisk)
    # Verify ramdisk preservation after the new kernel changes its offset.
    new_size = struct.unpack_from("<I", image, 8)[0]
    new_offset = common.PAGE + ((new_size + common.PAGE - 1) // common.PAGE) * common.PAGE
    common.require(image[new_offset:new_offset + rsize] == ramdisk, "Ramdisk changed")
    folder = common.OUT / "rmx1931-414-reference" / common.digest(image)[:12]
    common.require(not folder.exists(), f"Keep existing pair intact: {folder}")
    folder.mkdir(parents=True)
    (folder / "boot-reference.img").write_bytes(image)
    (folder / "config").write_bytes((build / ".config").read_bytes())
    sums = []
    for name, title, before, payload in (
        ("RMX1931-REFERENCE-4.14.zip", "RMX1931 packet-matched controller reference",
         common.ORIGINAL, image),
        ("RMX1931-RESTORE-4.14.zip", "Restore original RMX1931 boot",
         common.digest(image), original),
    ):
        script = (common.HERE / "update-binary.in").read_text()
        for key, value in {
            "TITLE": title, "BEFORE": before, "AFTER": common.digest(payload),
            "DTBO": common.DTBO, "RESULT": "Reboot System for Android 14.",
        }.items():
            script = script.replace(f"@{key}@", value)
        path = folder / name
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            entry = zipfile.ZipInfo("META-INF/com/google/android/update-binary")
            entry.external_attr = 0o100755 << 16
            archive.writestr(entry, script)
            archive.writestr("META-INF/com/google/android/updater-script",
                            "# Installation handled by update-binary\n")
            archive.writestr("boot.img", payload)
            archive.writestr("README.txt",
                            "Read-only 4.14 reference using original Android ramdisk.\n"
                            "Not the RAM-only 6.18 diagnostic; no 90-second timer.\n"
                            "Collect /proc/version over ADB, reboot to TWRP, restore "
                            "the paired original boot and verify Android startup.\n")
        sums.append(f"{common.digest(path.read_bytes())}  {name}")
    for name in ("boot-reference.img", "config"):
        sums.append(f"{common.digest((folder / name).read_bytes())}  {name}")
    (folder / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(folder)
    print("\n".join(sums))


if __name__ == "__main__":
    main()
