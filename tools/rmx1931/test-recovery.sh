#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Host-only validation for fixed-token and timed recovery.
set -euo pipefail
cd "$(dirname "$0")/../.."

bash -n tools/rmx1931/init tools/rmx1931/return-recovery
python3 -m py_compile tools/rmx1931/recover.py

python3 - <<'PY'
import ast
from pathlib import Path
import subprocess
import tempfile

source = Path("tools/rmx1931/recovery.c")
timer = Path("tools/rmx1931/return-recovery").read_text()
ast.parse(Path("tools/rmx1931/recover.py").read_text())

with tempfile.TemporaryDirectory() as tmp:
    helper = Path(tmp) / "recovery-host-test"
    subprocess.run(
        ["gcc", "-DHOST_TEST", "-Wall", "-Werror", str(source), "-o", str(helper)],
        check=True,
    )
    request = b"RMX1931-RETURN-TO-RECOVERY\n"
    for data in (
        b"", b"recovery\n", request[:-1], b"x" + request,
        request[:-1] + b"x\n", b"\0" + request,
        b"A" * 10000 + request, b"reboot bootloader\n",
    ):
        result = subprocess.run([helper], input=data)
        assert result.returncode == 1, (data, result.returncode)
    assert subprocess.run([helper], input=b"junk\n" + request).returncode == 0

    script = (timer
              .replace("/bin/busybox sleep 90", "/bin/busybox sleep 0")
              .replace("/bin/busybox sleep 3", "exit $?")
              .replace("/bin/recovery", str(helper))
              .replace("/dev/kmsg", "/dev/null"))
    subprocess.run(
        ["busybox", "ash", "-c", script, "test", "timer"],
        check=True, timeout=5,
    )
    assert subprocess.run(
        ["busybox", "ash", "-c", script, "test", "unknown"]
    ).returncode == 1

print("PASS: fixed recovery token, rejected invalid input, and timer-triggered request")
PY
