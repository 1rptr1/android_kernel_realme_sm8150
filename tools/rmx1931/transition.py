#!/usr/bin/env python3
"""Build an exact diagnostic A -> B TWRP ZIP locally. Never access a phone."""
import argparse
import re
import zipfile
from package import BACKUP, DEST, ORIGINAL, digest, package, require


def verified_pair(tag):
    require(re.fullmatch("[0-9a-f]{12}", tag), "Expected a 12-digit diagnostic ID")
    folder = DEST / tag
    sums = {name: sha for sha, name in (line.split() for line in
            (folder / "SHA256SUMS").read_text().splitlines())}
    image = (folder / "boot-diagnostic.img").read_bytes()
    sha = digest(image)
    require(sha.startswith(tag) and sha == sums["boot-diagnostic.img"] and
            len(image) == 100663296 and sha != ORIGINAL, "Invalid diagnostic image")
    for name, before, after in [
            ("RMX1931-DIAG-6.18.zip", ORIGINAL, sha),
            ("RMX1931-RESTORE-4.14.zip", sha, ORIGINAL)]:
        path = folder / name
        require(digest(path.read_bytes()) == sums[name], "ZIP hash mismatch")
        with zipfile.ZipFile(path) as z:
            script = z.read("META-INF/com/google/android/update-binary").decode().splitlines()
            require("before=" + before in script and "after=" + after in script and
                    digest(z.read("boot.img")) == after, "Wrong installer or payload")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("target")
    args = parser.parse_args()
    require(args.current != args.target, "Same image: reboot from TWRP, no flash")
    require(digest((BACKUP / "boot.img").read_bytes()) == ORIGINAL, "Bad backup")
    before = digest(verified_pair(args.current))
    image = verified_pair(args.target)
    folder = DEST / args.target
    name = f"FROM-{args.current}-TO-{args.target}.zip"
    require(not (folder / name).exists(), "Existing transition: verify its saved checksum")
    line = package(folder, name, "RMX1931 diagnostic transition",
                   "Timed TWRP return. Use the target restore ZIP at batch end.",
                   before, image)
    (folder / (name + ".sha256")).write_text(line + "\n")
    print(folder, line, sep="\n")


if __name__ == "__main__":
    main()
