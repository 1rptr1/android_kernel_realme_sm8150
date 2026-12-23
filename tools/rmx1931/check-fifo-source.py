#!/usr/bin/env python3
"""Run the held-end request helper against a recording MMIO mock."""
from pathlib import Path
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[2] / "drivers/gpu/drm/msm/dsi/dsi_host.c").read_text()
body = source[source.index("#define RMX1931_TPG_DMA_FIFO_RESET"):source.index("static int dsi_cmd_dma_tx(")]
mock = """
#include <assert.h>
#include <errno.h>
typedef unsigned u32;
#define MIPI_DSI_MODE_VIDEO 1
#define MIPI_DSI_DCS_READ 6
#define MIPI_DSI_SET_MAXIMUM_RETURN_PACKET_SIZE 0x37
#define REG_DSI_TEST_PATTERN_GEN_CTRL 0x158
#define REG_DSI_DMA_LEN 0x48
#define REG_DSI_TRIG_DMA 0x8c
#define DSI_TEST_PATTERN_GEN_CTRL_CMD_DMA_PATTERN_SEL(x) ((x)<<16)
#define CMD_DMA_CUSTOM_PATTERN_DMA_FIFO 3
#define DSI_TEST_PATTERN_GEN_CTRL_TPG_DMA_FIFO_MODE 4
#define DSI_TEST_PATTERN_GEN_CTRL_CMD_DMA_TPG_EN 2
struct msm_dsi_host {
 unsigned sofef03f_m,id,mode_flags,ctrl_size,channel,rmx_fifo_pulses,dma_comp;
 struct {unsigned fifo_sent,tx_seen,tx_header[4],fifo_ctrl[2],fifo_words[2];} rmx_rx;
};
static unsigned regs[512], writes, words[16], timeout;
#define dsi_read(h,r) regs[r]
#define dsi_write(h,r,v) do {regs[r]=(v);words[writes++]=(v);} while(0)
#define reinit_completion(c) (*(c)=0)
#define atomic_inc(p) (++*(p))
#define udelay(n) assert(n==1)
#define wmb() assert(regs[0x48]==4)
#define wait_for_completion_timeout(c,t) (!timeout)
"""
tests = """
int main(void) {
 struct msm_dsi_host h={.sofef03f_m=1,.ctrl_size=0x300};
 assert(rmx1931_fifo_read_request(&h,8)==-EINVAL && !writes);
 regs[0x158]=1;
 assert(rmx1931_fifo_read_request(&h,4)==-EBUSY && !writes);
 regs[0x158]=0;
 assert(rmx1931_fifo_read_request(&h,4)==4);
 assert(writes==8 && words[0]==0x30006 && words[1]==0x80370001 && !words[2]);
 assert(!regs[0x158] && !regs[0x1e8]);
 assert(rmx1931_fifo_read_request(&h,4)==-EINVAL);
 h.rmx_rx.tx_seen=1; h.rmx_rx.tx_header[0]=0x0c; timeout=1;
 assert(rmx1931_fifo_read_request(&h,4)==-ETIMEDOUT);
 assert(writes==16 && words[9]==0xa006000c && !words[10]);
 assert(!regs[0x158] && !regs[0x1e8] && h.rmx_fifo_pulses==2);
 assert(rmx1931_fifo_read_request(&h,4)==-EINVAL);
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "fifo"
    subprocess.run(["gcc", "-Wall", "-Werror", "-x", "c", "-", "-o", exe],
                   input=mock + body + tests, text=True, check=True)
    subprocess.run([exe], check=True)
print("PASS: FIFO headers, guards, padding and cleanup")
