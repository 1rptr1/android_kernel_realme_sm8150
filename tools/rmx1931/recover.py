#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Request the fixed TWRP reboot command from an RMX1931 diagnostic."""
import errno
import os
from pathlib import Path
import termios
import time
import tty

from observe import diagnostic_usb

REQUEST = b"RMX1931-RETURN-TO-RECOVERY\n"


def retry_busy(deadline, func, *args):
    while True:
        try:
            return func(*args)
        except (OSError, termios.error) as exc:
            if exc.args[0] != errno.EAGAIN:
                raise
            if time.monotonic() >= deadline:
                raise TimeoutError("Diagnostic port busy for 3 seconds") from exc
            time.sleep(0.05)


def send(fd):
    deadline = time.monotonic() + 3
    old = retry_busy(deadline, termios.tcgetattr, fd)
    try:
        retry_busy(deadline, tty.setraw, fd, termios.TCSANOW)
        remaining = b"\n" + REQUEST
        while remaining:
            n = retry_busy(deadline, os.write, fd, remaining)
            if n <= 0:
                raise OSError("Incomplete USB write")
            remaining = remaining[n:]
    finally:
        try:
            termios.tcsetattr(fd, termios.TCSANOW, old)
        except termios.error:
            pass


def main():
    usb = diagnostic_usb()
    if usb is None:
        raise SystemExit("No RMX1931 diagnostic detected. Wait for USB enumeration.")
    if "return=90s" not in (usb / "configuration").read_text().split():
        raise SystemExit("This diagnostic does not advertise timed recovery.")
    ports = [p for p in Path("/sys/class/tty").glob("ttyACM*")
             if usb in p.resolve().parents]
    if len(ports) != 1:
        raise SystemExit("Expected one diagnostic serial port.")
    port = ports[0]
    try:
        fd = retry_busy(
            time.monotonic() + 3, os.open, "/dev/" + port.name,
            os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK,
        )
    except OSError as exc:
        raise SystemExit(f"Cannot open diagnostic serial port ({exc}).")
    try:
        info = os.fstat(fd)
        dev_path = Path("/sys/dev/char") / f"{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}"
        if dev_path.resolve() != port.resolve() or diagnostic_usb() != usb:
            raise SystemExit("Device changed during open.")
        send(fd)
    except (OSError, termios.error) as exc:
        raise SystemExit(f"USB interrupted ({exc}). Check TWRP before retrying.")
    finally:
        os.close(fd)
    print("Recovery requested. Confirm TWRP on the phone before restoring.")


if __name__ == "__main__":
    main()
