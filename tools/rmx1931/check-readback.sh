#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
cd "$(dirname "$0")/../.."
test_binary=$(mktemp "${TMPDIR:-/tmp}/rmx1931-readback-XXXXXX")
trap 'rm -f "$test_binary"' EXIT
"${HOSTCC:-gcc}" -std=c11 -Wall -Wextra -Werror \
    tools/rmx1931/check-readback.c -o "$test_binary"
"$test_binary"
