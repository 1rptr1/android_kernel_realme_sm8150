#!/usr/bin/env python3
"""Repack the verified series baseline with one diagnostic command-line flag."""
import json
import struct

import package as common


def main():
    baseline = common.DEST / "86ac90f35666"
    expected = "86ac90f3566609773933d0d69ad3b197453a09011013920ee95754a48598eb77"
    original = (common.BACKUP / "boot.img").read_bytes()
    old = (baseline / "boot-diagnostic.img").read_bytes()
    common.require(common.digest(original) == common.ORIGINAL, "Original boot mismatch")
    common.require(common.digest(old) == expected, "Series baseline mismatch")
    kernel = (baseline / "Image.gz").read_bytes()
    initrd = (baseline / "initramfs.cpio.gz").read_bytes()
    common.require(common.make_boot(original, kernel, initrd) == old,
                   "Default packager no longer reproduces baseline")
    flag = b" arm-smmu.disable_bypass=0"
    image = common.make_boot(original, kernel, initrd, flag)
    common.require(image[64:576].split(b"\0", 1)[0] ==
                   old[64:576].split(b"\0", 1)[0] + flag, "Unexpected command line")
    # Only the header command line and unsigned AVB payload digest may differ.
    vb_offset = struct.unpack_from(">Q", old, len(old) - 64 + 20)[0]
    before, after = bytearray(old), bytearray(image)
    for start, size in ((64, 512), (vb_offset + 256 + 168, 32)):
        before[start:start + size] = after[start:start + size]
    common.require(before == after, "Change outside command line/payload digest")
    folder = common.DEST / common.digest(image)[:12]
    common.require(not folder.exists(), f"Keep existing pair intact: {folder}")
    folder.mkdir(parents=True)
    (folder / "boot-diagnostic.img").write_bytes(image)
    metadata = {
        "baseline_boot_sha256": expected,
        "extra_cmdline": flag.decode().strip(),
        "kernel_sha256": common.digest(kernel),
        "initramfs_sha256": common.digest(initrd),
        "scope": "Unmatched/unattached bypass only; not a bypass of translated MDSS contexts",
        "diagnostic_only": True,
    }
    (folder / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    sums = [
        common.package(folder, "RMX1931-RESTORE-4.14.zip", "Restore original RMX1931 boot",
                       "Reboot System for Android 14.", common.digest(image), original),
        common.package(folder, "RMX1931-DIAG-6.18.zip",
                       "RMX1931 diagnostic unmatched-stream bypass test",
                       "Automatic TWRP return after 90 seconds. Restore 4.14 before rebooting System.",
                       common.ORIGINAL, image),
    ]
    for name in ("boot-diagnostic.img", "metadata.json"):
        sums.append(f"{common.digest((folder / name).read_bytes())}  {name}")
    (folder / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(folder, *sums, sep="\n")


if __name__ == "__main__":
    main()
