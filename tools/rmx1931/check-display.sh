#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Isolate compile checks from the hardware-tested touch configuration.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$(pwd -P)
workspace=$(dirname "$root")
out="$workspace/kernel-out/android17-display"
libs="$workspace/toolchain/rootfs/usr/lib"
export LD_LIBRARY_PATH="$libs/x86_64-linux-gnu:$libs/llvm-17/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
kbuild=(make "O=$out" ARCH=arm64 "LLVM=$libs/llvm-17/bin/" HOSTCC=gcc HOSTCXX=g++ "-j${JOBS:-14}")
"${kbuild[@]}" gki_defconfig
scripts/kconfig/merge_config.sh -m -Q -O "$out" "$out/.config" \
    arch/arm64/configs/rmx1931_{touch,storage,platform}.fragment tools/rmx1931/display.fragment
"${kbuild[@]}" olddefconfig
while read -r setting; do
    if [[ $setting == CONFIG_* || $setting == "# CONFIG_"* ]]; then
        grep -Fxq "$setting" "$out/.config" || { echo "Missing $setting" >&2; exit 1; }
    fi
done < tools/rmx1931/display.fragment
"${kbuild[@]}" drivers/clk/qcom/dispcc-sm8250.o drivers/gpu/drm/msm/
python3 tools/rmx1931/check-panel.py
python3 tools/rmx1931/panel-data.py
python3 tools/rmx1931/check-pattern.py
bash tools/rmx1931/check-readback.sh
"${kbuild[@]}" drivers/gpu/drm/panel/panel-samsung-sofef03f-m.o \
    arch/arm64/kernel/rmx1931-display.dtb.o arch/arm64/kernel/rmx1931-fdt.o
if [[ ${1:-} == --image ]]; then
    shift
    "${kbuild[@]}" Image.gz modules
    python3 tools/rmx1931/package.py --display "$@"
fi
