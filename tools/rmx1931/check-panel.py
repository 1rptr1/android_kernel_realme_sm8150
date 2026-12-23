#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Offline comparison of stock SOFEF03F_M DSC packets and the MSM host."""
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT.parent / "kernel-out/rmx1931_reference"
PANEL = ("/soc/qcom,mdss_mdp@ae00000/"
         "qcom,mdss_dsi_samsung_sofef03f_m_fhd_plus_90fps_cmd")


def get(blob, node, key, fmt="u"):
    return subprocess.check_output(
        ["fdtget", "-t", fmt, blob, node, key], text=True).strip()


def payloads(data):
    pos = 0
    while pos < len(data):
        if pos + 7 > len(data):
            raise ValueError("Short DSI header")
        size = int.from_bytes(data[pos + 5:pos + 7], "big")
        pos += 7
        if size == 0 or pos + size > len(data):
            raise ValueError("Invalid DSI payload size")
        yield data[pos:pos + size]
        pos += size


def check(blob, index):
    display = "/soc/qcom,dsi-display@25"
    assert get(blob, display, "qcom,dsi-panel") == get(blob, PANEL, "phandle")
    assert get(blob, PANEL, "oppo,mdss-dsi-vendor-name", "s") == "SOFEF03F_M"
    props = subprocess.check_output(["fdtget", "-p", blob, PANEL], text=True)
    assert "qcom,mdss-dsi-tx-eot-append" not in props.splitlines()
    node = f"{PANEL}/qcom,mdss-dsi-display-timings/timing@{index}"

    def field(name):
        return int(get(blob, node, "qcom,mdss-" + name))

    hz = field("dsi-panel-framerate")
    if index == 0:
        assert field("dsi-panel-clockrate") == 1107000000
        assert field("mdp-transfer-time-us") == 8000
        for axis, expected in [("h", (32, 16, 16)), ("v", (12, 4, 12))]:
            assert tuple(field(f"dsi-{axis}-{part}") for part in
                         ("front-porch", "pulse-width", "back-porch")) == expected
        for cmd, mode in [("on-command", "lp"), ("off-command", "lp"),
                          ("post-on-backlight", "hs")]:
            assert get(blob, node, f"qcom,mdss-dsi-{cmd}-state", "s") == f"dsi_{mode}_mode"
    raw = bytes(map(int, get(blob, node, "qcom,mdss-dsi-on-command", "bu").split()))
    packets = list(payloads(raw))
    pps, = [p[1:] for p in packets if p[0] == 0x9e]
    assert len(pps) == 128
    h, w, sh, sw, chunk = struct.unpack_from(">5H", pps, 6)
    assert (w, h) == (field("dsi-panel-width"), field("dsi-panel-height"))
    assert (sw, sh) == (field("dsc-slice-width"), field("dsc-slice-height"))
    assert ((pps[4] & 3) << 8 | pps[5]) == field("dsc-bit-per-pixel") * 16
    group = field("dsc-slice-per-pkt")
    assert (hz, w, h, sw, sh, chunk, group) == ((60, 90)[index], 1080, 2400, 540, 30, 540, 2)
    print(blob.name, hz, "Hz,", len(packets), "on packets,", w // sw // group,
          "packet per line, DCS word count", chunk * group + 1)
    return raw


def test_host():
    src = (ROOT / "drivers/gpu/drm/msm/dsi/dsi_host.c").read_text()
    fn = src[src.index("static u32 dsi_dsc_slices_per_packet("):
             src.index("static void dsi_update_dsc_timing(")]
    harness = """
#include <assert.h>
#include <stdbool.h>
typedef unsigned int u32;
#define MIPI_DSI_MODE_VIDEO 1
struct drm_dsc_config { int pic_width, pic_height, slice_count,
                        slice_width, slice_height, slice_chunk_size; };
struct msm_dsi_host { bool sofef03f_m; int mode_flags; struct drm_dsc_config *dsc; };
""" + fn + """
int main(void) {
    struct drm_dsc_config cfg = {1080, 2400, 2, 540, 30, 540};
    struct msm_dsi_host host = {true, 0, &cfg};
    u32 n = dsi_dsc_slices_per_packet(&host);
    assert(n == 2 && cfg.slice_count / n == 1 && cfg.slice_chunk_size * n + 1 == 1081);
    host.sofef03f_m = false;
    assert(dsi_dsc_slices_per_packet(&host) == 1);
    host.sofef03f_m = true;
    host.mode_flags = MIPI_DSI_MODE_VIDEO;
    assert(dsi_dsc_slices_per_packet(&host) == 1);
    host.mode_flags = 0;
    cfg.slice_count = 1;
    assert(dsi_dsc_slices_per_packet(&host) == 1);
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "host"
        subprocess.run(["gcc", "-Wall", "-Werror", "-x", "c", "-", "-o", exe],
                       input=harness, text=True, check=True)
        subprocess.run([exe], check=True)
    print("MSM packet helper and one-slice fallback cases passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization to enable checks")
    for index in (0, 1):
        assert check(REF / "ufs-stock-0.dtb", index) == check(REF / "ufs-stock-1.dtb", index)
    test_host()
