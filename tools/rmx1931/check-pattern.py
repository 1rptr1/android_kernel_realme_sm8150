#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run the RAM diagnostic with host BusyBox against temporary files."""
from pathlib import Path
import subprocess
import hashlib
import tempfile

source = Path(__file__).with_name("display-init").read_text()
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    fb = root / "fb0"
    light = root / "brightness"
    status = root / "panel-status"
    script = (source.replace("/bin/busybox", "busybox")
              .replace("/sys/class/graphics/fb0", temp)
              .replace("/sys/class/backlight/rmx1931-panel/brightness", str(light))
              .replace("/dev/fb0", str(fb)).replace("/dev/panel-status", str(status))
              .replace("! -c ", "! -f ").replace("$bb sleep", ":")
              .replace("/sys/kernel/debug/dri", str(root / "debug"))
              .replace("/dev/frame-", str(root / "frame-")))
    assert "/sys/" not in script and "/dev/fb" not in script
    for name, value in dict(name="msm-kmsdrmfb", virtual_size="1080,2400",
                            bits_per_pixel="32", stride="4352").items():
        (root / name).write_text(value + "\n")
    fb.touch()
    light.touch()
    subprocess.run(["busybox", "ash"], input=script, text=True, check=True)
    for phase in ("prewrite", "postwrite", "sent", "held"):
        snapshot = (root / f"frame-{phase}").read_text()
        assert f"FRAME_BEGIN phase={phase}" in snapshot
        assert f"FRAME_END phase={phase}" in snapshot
        assert "missing-debugfs=1" in snapshot
    assert fb.read_bytes() == b"".join(bytes([v]) * (4352 * 600) for v in (16, 64, 128, 192))
    assert light.read_text().strip() == "128"
    assert status.read_text().strip() == "held name=msm-kmsdrmfb size=1080x2400 bits=32 pitch=4352 brightness=128"
    expected_crc = hashlib.sha256(fb.read_bytes()).hexdigest()
    for phase in ("sent", "held"):
        assert f"FB_CONTENT phase={phase} sha256={expected_crc} bytes=10444800 expected_bytes=10444800" in (root / f"frame-{phase}").read_text()
    for filename, value, reason in [("stride", "0", "pitch"), ("name", "unknown", "name"),
                                    ("virtual_size", "720,1200", "size")]:
        path = root / filename
        saved = path.read_text()
        path.write_text(value + "\n")
        fb.write_bytes(b"untouched")
        light.write_text("untouched")
        assert subprocess.run(["busybox", "ash"], input=script, text=True).returncode == 1
        assert status.read_text().strip() == reason
        assert fb.read_bytes() == b"untouched" and light.read_text() == "untouched"
        path.write_text(saved)
    for reason in ("ready:-11", "29:-110", "51:-22", "unknown"):
        log = f"RMX1931 backlight level=128 failure={reason}"
        failed = script.replace('echo 128 >"$light"', "false").replace(
            "$bb dmesg", f"echo '{log}'")
        assert subprocess.run(["busybox", "ash"], input=failed, text=True).returncode == 1
        assert status.read_text().startswith(f"light:{reason}:unseen name=msm-kmsdrmfb ")
print("PASS: pattern, held brightness, invalid framebuffer and backlight failures")
start = source.index("$bb awk '\n") + len("$bb awk '")
end = source.index("')", start)
result = subprocess.check_output(
    ["busybox", "awk", source[start:end]],
    input="[ 1.2] panel: packet 1 (9e) failed: -110\n"
          "[ 2.3] panel: RMX1931 backlight level=128 failure=ready:-11\n",
    text=True).strip()
assert result == "pkt1-9e:-110", result
