# RMX1931 diagnostic boot

## Touchscreen validation

The host-only touch parser test covers strict RMX1931 identity checks,
non-strict S3706-family bring-up, status errors, I2C errors, empty frames,
single touch, sparse and ten-slot frames, releases, invalid coordinates and
frame recovery. It also checks that the USB snapshot parser exports the
latest aggregate touch counters:

```text
bash tools/rmx1931/test-touch.sh
```

For each phone, record model, board ID, DT node, I2C address, controller
firmware ID, reset/IRQ GPIOs, supplies, coordinates and kernel release. Enable
`synaptics,strict-identity` only for the exact verified RMX1931 layout.

This is a local experiment for the RMX1931L1 with stock overlay index 0.
It cannot start Android. A successful boot may still show the original logo.
The diagnostic runs in RAM and does not mount or format phone storage.
The TWRP installer writes the boot partition only. The first diagnostic
(boot hash starting 3aedc481) reached init, UFS and USB on this phone.
Its paired restore returned the phone to Android 14. Treat each newer
build as untested until verified on the handset.

## Recovery and observation

The Linux host now has a diagnostic-only uaccess rule at
/etc/udev/rules.d/71-rmx1931-diag.rules. It matches the gadget's vendor,
product, serial and product string; other serial devices are unaffected.
After enumeration, verify the ttyACM node's ACL if access fails. A system
rule installation is not proof of access: the stage-trace run verified
that the active user could open the node and receive records.

Display diagnostics replay bounded DSI_STAGE and DMA-timeout kernel
records over ACM before TRACE_END. Run observe.py before booting the
diagnostic so the one-shot trace is not missed. Output contains kernel
event timestamps and host monotonic receipt times. It is a filtered
retained trace, not a full live dmesg shell. Missing stages are not proof
that the corresponding hardware operation failed; inspect call order.

Keep both ZIPs and the raw pre-test boot backup on the host. The original
TWRP recovery must remain available by hardware keys. The recovery ZIP
accepts only this exact diagnostic image or the already restored boot.
Builds are paired by hash. Keep the two ZIPs from the same output folder
together. Use the folder name to distinguish them when copying to TWRP.
For an interrupted write, recover the exact original 96 MiB boot image
from the host in TWRP and compare the partition SHA-256 before reboot.
Do not wipe data. The separate stock DTBO ZIP cannot restore boot.

Every diagnostic image requests a reboot to TWRP 90 seconds after init starts.
The host can request it earlier after the USB snapshot advertises `return=90s`:
stop `observe.py`, then run:

```text
python3 tools/rmx1931/recover.py
```

The USB command accepts only the fixed recovery token; it cannot select another
reboot target. A sent request is not proof of recovery: wait for TWRP, install
the restore ZIP paired with that diagnostic, and verify Android before another
test. The timer retries every 3 seconds if Linux returns from the recovery
restart request. A boot hang before init, a failed shutdown, or a broken PMIC/
bootloader path can still require the hardware recovery keys. Never reboot
System from TWRP before installing the matching restore ZIP, or the diagnostic
will start again.

Run the host-only recovery checks with `bash tools/rmx1931/test-recovery.sh`.

During a supervised run, watch the host for the USB product
`RMX1931 kernel diagnostic` and its CDC ACM serial device. Run
`python3 tools/rmx1931/observe.py` on the host. The S3706 driver diagnostic
waits about 24 seconds from init before publishing its USB snapshot.
With the USB cable connected, during the first 20 seconds after the logo
appears:

1. Tap the middle of the screen and lift each time.
2. Place two fingers on the screen together, then lift both.
3. Repeat a tap and lift once more.

No panel output is required. The USB snapshot is fixed at enumeration; live
serial, if readable, repeats every three seconds.

- `sensor=bound` means the driver checked the layout, configured the
  controller, registered the input and acquired the IRQ.
- `touch=present` means the input device exists.
- `contact=seen` means the driver received an active, in-range contact.
  No contact coordinates are logged or sent over USB.
- `contact=unseen` can include a missed test window. It is inconclusive.
- `frames=` counts successfully decoded frames with the controller touch flag.
- `max_contacts=` is the peak number of valid contact slots in a decoded frame.
- `releases=` counts slots released between frames, including slots force
  released after a frame error or suspend; it is not a count of physical lift
  gestures.
- `fault=` reports recognized startup, IRQ or frame errors in dmesg.
  An empty fault history cannot rule out an error.
- If the USB descriptor approaches its 126-character limit, compact fields
  `c=`, `e=`, `n=`, `m=`, and `r=` mean contact, fault, frames,
  max_contacts, and releases respectively. The recovery marker is preserved.
- Coordinates are used only for the local input report. The diagnostic logs
  and USB snapshot expose aggregate counts only, never touch coordinates.

A passing multi-touch run should show `contact=seen`, nonzero `frames`, and
`max_contacts` of at least 2 after the two-finger step. `releases` should
increase after lift-offs, but its exact value depends on controller frames and
error/suspend recovery. These aggregates do not verify coordinate accuracy,
gesture handling, or suspend/resume behavior.

Return to TWRP with the hardware keys and collect console and dmesg records
from /sys/fs/pstore before any further reboot. Restore the matching 4.14 boot
through TWRP and verify Android startup. If the installer refuses a hash,
check the actual device and partitions before proceeding.

## Build

Run `bash tools/rmx1931/build.sh` from the kernel checkout. The workspace
must contain the LLVM 17 toolchain, the original installer BusyBox and the
verified Magisk boot and unchanged DTBO backups in
`../kernel-out/rmx1931_reference/crdroid-magisk-2026-12-27/`. Keep the unpatched
`../kernel-out/rmx1931_reference/crdroid-2026-12-24/boot.img` as the diagnostic
template only. New output pairs are under
`../kernel-out/rmx1931-6.18-diagnostic/magisk-1c86cd5d3b35/<boot-hash-prefix>/`.
The release contains a project-specific arm64 FDT fixup and a diagnostic
ramdisk. Keep the stock base DTB appended for vendor overlay processing.
The embedded tree is used only after the fixup succeeds. If the console
reports the vendor model, the native handoff has not been established.

## Optional 60 Hz display test

Run `bash tools/rmx1931/check-display.sh --image` from the kernel tree.
This uses a separate android17-display build directory. Both ZIPs land in
the same hash-named folder. Keep them paired. The board file in that
folder is named rmx1931-board.dtb for compatibility and contains the
display tree. The diagnostic does not load modules from storage.

Film from before reboot through recovery. The low bit of the kernel boot UUID selects S (even, no wait) or L
(odd, wait 14 seconds) after brightness. Both arms write four horizontal grey bands, darkest at the top,
once. The DSI window covers this write, not a redraw. The hold before the
panel read is 50 seconds. Record any flicker, corruption or blanking. Brightness is held
at 128 out of 1023 so a blank panel is not caused by the test itself. USB
reports `panel=sent` when the framebuffer write and brightness request
returned success; live serial also reports framebuffer name, size, bits,
stride, brightness, arm, delay_s and draw_start_s/draw_end_s (kernel uptime). Only visual inspection confirms the panel showed the
image. The USB configuration snapshot stays fixed.

`nofb` indicates that framebuffer or backlight nodes were unavailable.
`name`, `size`, `bits` and `pitch` indicate framebuffer validation failures.
`write` means framebuffer failure. For the brightness request, `p=light:29:-110`
means display-on timed out; `51` identifies the brightness command and
`ready` the readiness check. The last number is the signed Linux error.
`light:unknown` means no matching driver log. With very long counters the
snapshot omits sensor and touch binding fields to preserve the error and timer.
If the phone stays on
the logo, capture USB status anyway. Return to TWRP and restore Android
with this build's paired ZIP after the test.

### Consecutive display diagnostics in TWRP

Keep the host backup and all paired packages. Record each boot in a fresh
capture-<image ID>/runN.log under kernel-out; never truncate a prior run.
Use review/index-runs.py to compare saved logs offline; keep visual outcomes
in review/display-plan.md. No reboot is needed to reanalyze an existing log.

After timed recovery verify device, DTBO and full current boot hash. For an
unchanged image, reboot from TWRP without writing boot. For a different
verified pair, run python3 tools/rmx1931/transition.py CURRENT_ID TARGET_ID
using the two 12-character package folder names. Transfer the FROM…TO ZIP
and target restore ZIP, verify their SHA-256s on the phone, install only
the transition and verify the full target boot hash before rebooting.
The ordinary installer still requires the Magisk boot. TWRP RAM is lost
on reboot; keep both restore packages on the host. If the hash is unexpected
or recovery fails, stop the batch and recover rather than force a transition.
At batch end install the restore paired with the currently installed image
once; verify Magisk boot and DTBO and Android boot completion.

### Early-read experiment (build only)

Run `bash tools/rmx1931/check-display.sh --image --early-read` from the
kernel root. Without the last option the display image still uses S/L
draw timing and the held-end series. The probe image instead gates a
single 0x0c request with a kernel parameter and selects its time or a
no-read control in RAM. See CONTRIBUTING.md for eligibility and scoring.

After Boot32, only display-init launches the probe, after the brightness
write succeeds. Targets are absolute uptime 3, 6, 10 s or no read.
The old 1.6 s image must not be used for this revised series.
