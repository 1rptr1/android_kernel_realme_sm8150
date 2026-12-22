#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Observe the RMX1931 diagnostic gadget for up to 90 seconds on Linux."""
import argparse
from datetime import datetime, timezone
import errno
import os
from pathlib import Path
import select
import termios
import time
import tty


def diagnostic_usb(usb_path=None):
    for serial in Path("/sys/bus/usb/devices").glob("*/serial"):
        if usb_path is not None and serial.parent.name != usb_path:
            continue
        try:
            if (serial.read_text().strip() == "RMX1931-DIAG" and
                    (serial.parent / "product").read_text().strip() == "RMX1931 kernel diagnostic"):
                return serial.parent.resolve()
        except OSError:
            continue
    return None


def listen(device, deadline, follow_status=False, utc_receipt=False, through_recovery=False):
    # Disable echo so Linux's tty line discipline cannot send data back.
    fd = os.open(device, os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        previous = termios.tcgetattr(fd)
        tty.setraw(fd, termios.TCSANOW)
        pending = b""
        received = 0
        while time.monotonic() < deadline:
            if not select.select([fd], [], [], 1)[0]:
                continue
            try:
                data = os.read(fd, 4096)
            except OSError as error:
                if error.errno == errno.EIO and received:
                    break  # Timed recovery can disconnect the gadget.
                raise
            if not data:
                break
            receipt = (f" recv_utc={datetime.now(timezone.utc).isoformat(timespec='milliseconds')}"
                       f" recv_mono_ns={time.monotonic_ns()}" if utc_receipt else "")
            pending += data
            while b"\n" in pending:
                line, pending = pending.split(b"\n", 1)
                line = line.rstrip(b"\r").decode("ascii", "replace")
                if line.startswith("RMX1931 ") and line.isprintable():
                    print(f"host={time.monotonic():.3f}{receipt} {line}", flush=True)
                    received += 1
                    if line == "RMX1931 TRACE_END" and not follow_status and not through_recovery:
                        return True
                    if follow_status and not through_recovery and " panel=held " in line:
                        return True
            pending = pending[-4096:]
        return received > 0
    finally:
        try:
            if "previous" in locals():
                try:
                    termios.tcsetattr(fd, termios.TCSANOW, previous)
                except termios.error as error:
                    if error.args[0] != errno.EIO:
                        raise
        finally:
            os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--follow-status", action="store_true",
                        help="Continue after TRACE_END until panel=held or the 90-second deadline")
    parser.add_argument("--utc", action="store_true",
                        help="Tag each serial line with host-read UTC/monotonic time; kernel replay event times remain separate")
    parser.add_argument("--through-recovery", action="store_true",
                        help="Continue past held status to capture the final panel intervention until USB disconnect")
    parser.add_argument("--usb-path", help="Pin observation to a physical USB path from adb devices -l, for example 1-11; never select another matching gadget")
    args = parser.parse_args()
    deadline = time.monotonic() + (120 if args.through_recovery else 90)
    seen = False
    denied = False
    snapshot = None
    while time.monotonic() < deadline:
        usb = diagnostic_usb(args.usb_path)
        if usb:
            if not seen:
                print("Diagnostic init reached USB enumeration.", flush=True)
                seen = True
            if snapshot is None:
                try:
                    value = (usb / "configuration").read_text().strip()
                except OSError:
                    value = ""
                if (value.startswith(("RMX1931 ufs=", "RMX1931 stage="))
                        and value.isascii() and value.isprintable()):
                    print("USB snapshot", value[:126], flush=True)
                    snapshot = time.monotonic()
            for port in Path("/sys/class/tty").glob("ttyACM*"):
                if usb not in port.resolve().parents:
                    continue
                device = Path("/dev") / port.name
                try:
                    if device.exists() and listen(device, deadline, args.follow_status, args.utc, args.through_recovery):
                        return
                except PermissionError:
                    if not denied:
                        print(f"Waiting for read access to {device}", flush=True)
                        denied = True
                except FileNotFoundError:
                    continue
        time.sleep(0.5)
    raise SystemExit("No serial status received." if seen else "No diagnostic gadget detected.")


if __name__ == "__main__":
    main()
