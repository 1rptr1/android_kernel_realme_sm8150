#!/sbin/sh
# SPDX-License-Identifier: GPL-2.0-only
# This ZIP is paired with one exact device configuration and boot image.
out=/proc/self/fd/$2
archive=$3
boot=/dev/block/bootdevice/by-name/boot
dtbo=/dev/block/bootdevice/by-name/dtbo
before=1c86cd5d3b35482f11d41cf37c376a7abffdc50f91c8239e95b7b9168df17582
after=85cdf6cd6a5d4bcc11e25f5423df5ac70331c43087c6876cc1f3b1de33cf04e7

say() {
    printf 'ui_print %s\nui_print\n' "$*" >"$out"
}
fail() {
    say "$*"
    exit 1
}
digest() {
    result=$(sha256sum "$1") || return 1
    printf '%s' "${result%% *}"
}

say "RMX1931 Linux 6.18 diagnostic only"
[ -n "$(getprop ro.twrp.version)" ] || fail "Run in TWRP recovery."
case "$(getprop ro.product.device)" in
    RMX1931L1|RMX1931|samurai) ;;
    *) fail "Unexpected device. Stopping." ;;
esac
[ -b "$boot" ] && [ -b "$dtbo" ] || fail "Boot or DTBO missing."
[ "$(blockdev --getsize64 "$boot")" = 100663296 ] || fail "Unexpected boot size."
[ "$(digest "$dtbo")" = 448037b45ba23a596062c14f3d1a6137097a594dcc7c44ccfc35c3a0681ce6cd ] || fail "DTBO differs from the original."
current=$(digest "$boot") || fail "Cannot read boot."
if [ "$current" = "$after" ]; then
    say "Already installed."
    exit 0
fi
[ "$current" = "$before" ] || fail "Unexpected boot image. No write performed."
work=$(mktemp -d /tmp/samurai.XXXXXX) || fail "Cannot allocate recovery RAM."
trap 'rm -f "$work/boot.img"; rmdir "$work"' EXIT
unzip -p "$archive" boot.img >"$work/boot.img" || fail "Extraction failed."
[ "$(digest "$work/boot.img")" = "$after" ] || fail "Image checksum mismatch."
say "Writing boot only. Keep USB connected."
dd if="$work/boot.img" of="$boot" bs=1048576 || fail "Write failed. Stay in TWRP."
sync || fail "Sync failed. Stay in TWRP."
[ "$(digest "$boot")" = "$after" ] || fail "Readback failed. Stay in TWRP."
say "Boot readback verified. Automatic TWRP return after 90 seconds. Restore 4.14 before rebooting System."
exit 0
