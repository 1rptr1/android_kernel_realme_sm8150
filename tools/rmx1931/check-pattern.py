#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run the RAM diagnostic with host BusyBox against temporary files."""
from pathlib import Path
import subprocess
import hashlib
import tempfile

source = Path(__file__).with_name("display-init").read_text()
def check_arm(bit, arm, delay):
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
                  .replace("/dev/frame-", str(root / "frame-"))
                  .replace("/dev/panel-read", str(root / "panel-read")))
        script = script.replace("/proc/sys/kernel/random/boot_id", str(root / "boot_id"))
        assert "/sys/" not in script and "/dev/fb" not in script
        for name, value in dict(name="msm-kmsdrmfb", virtual_size="1080,2400",
                                bits_per_pixel="32", stride="4352").items():
            (root / name).write_text(value + "\n")
        script = script.replace("draw_bands() {", "draw_bands() {\n echo draw >>" + str(root / "events"))
        script = script.replace('if ! echo 128', f'echo light >>{root / "events"}\nif ! echo 128')
        (root / "boot_id").write_text(bit + "\n")
        script = script.replace(': "$delay"', f'echo wait$delay >>{root / "events"}')
        script = script.replace("frame_snapshot sent", "echo sent >>" + str(root / "events") + "\nframe_snapshot sent")
        fb.touch()
        light.touch()
        subprocess.run(["busybox", "ash"], input=script, text=True, check=True)
        assert (root / "events").read_text().splitlines() == ["light"] + (["wait14"] if delay else []) + ["draw", "sent"]
        for phase in ("prewrite", "postwrite", "sent", "held"):
            snapshot = (root / f"frame-{phase}").read_text()
            assert f"FRAME_BEGIN phase={phase}" in snapshot
            assert f"FRAME_END phase={phase}" in snapshot
            assert "missing-debugfs=1" in snapshot
        assert fb.read_bytes() == b"".join(bytes([v]) * (4352 * 600) for v in (16, 64, 128, 192))
        assert light.read_text().strip() == "128"
        intervention = (root / "panel-read").read_text()
        assert "phase=held-end timeout_s=5" in intervention
        assert "missing-debugfs=1 inconclusive=1" in intervention
        assert "PANEL_INTERVENTION_END" in intervention
        assert f"brightness=128 arm={arm} delay_s={delay} draw_start_s=" in status.read_text()
        assert status.read_text().startswith("held ") and " draw_end_s=" in status.read_text()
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
            fb.write_bytes(b"untouched")
            assert subprocess.run(["busybox", "ash"], input=failed, text=True).returncode == 1
            assert fb.read_bytes() == b"untouched"
            assert status.read_text().startswith(f"light:{reason}:unseen name=msm-kmsdrmfb ")
check_arm("0", "S", 0)
check_arm("f", "L", 14)
print("PASS: pattern, held brightness, invalid framebuffer and backlight failures")
start = source.index("$bb awk '\n") + len("$bb awk '")
end = source.index("')", start)
result = subprocess.check_output(
    ["busybox", "awk", source[start:end]],
    input="[ 1.2] panel: packet 1 (9e) failed: -110\n"
          "[ 2.3] panel: RMX1931 backlight level=128 failure=ready:-11\n",
    text=True).strip()
assert result == "pkt1-9e:-110", result

# The one-shot USB replay must retain the otherwise unprefixed error worker.
init_source = Path(__file__).with_name("init").read_text()
filter_start = init_source.index("\n\t\t\t\t/dsi_err_worker: status=/")
filter_end = init_source.index("\n\t\t\t' >/dev/ttyGS0", filter_start)
replay = subprocess.check_output(
    ["busybox", "awk", init_source[filter_start:filter_end]],
    input="[ 1.0] dsi_err_worker: status=8\n[ 2.0] dsi_err_worker: status=4\n[ 2.5] RMX1931 SPLIT_COMMIT check_mixers=2 check_seam=540\n[ 3.0] unrelated\n",
    text=True)
assert "status=8" in replay and "status=4" in replay
assert "unrelated" not in replay
assert "SPLIT_COMMIT check_mixers=2 check_seam=540" in replay
print("PASS: DSI error-worker replay retention")
