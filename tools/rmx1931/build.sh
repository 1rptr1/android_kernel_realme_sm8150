#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Local build only. No device access.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$(pwd -P)
workspace=$(dirname "$root")
out="$workspace/kernel-out/android17-storage"
libs="$workspace/toolchain/rootfs/usr/lib"
export LD_LIBRARY_PATH="$libs/x86_64-linux-gnu:$libs/llvm-17/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
kbuild=(make "O=$out" ARCH=arm64 "LLVM=$libs/llvm-17/bin/" HOSTCC=gcc HOSTCXX=g++ "-j${JOBS:-14}")

"${kbuild[@]}" gki_defconfig
scripts/kconfig/merge_config.sh -m -Q -O "$out" "$out/.config" \
    arch/arm64/configs/rmx1931_{touch,storage,platform}.fragment
"${kbuild[@]}" olddefconfig
"${kbuild[@]}" Image.gz modules qcom/sm8150-realme-samurai.dtb
python3 tools/rmx1931/package.py
