#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Host-only unit tests for the RMX1931 S3706-family validation path.
set -euo pipefail
cd "$(dirname "$0")/../.."

python3 - <<'PY'
from pathlib import Path
import subprocess
import tempfile

src = Path("drivers/input/touchscreen/rmx1931-s3706.c").read_text()
head = src[src.index("#define S3706_RECORD"):src.index("struct s3706 {")]
conf = src[src.index("static int s3706_configure"):src.index("static void s3706_power_off")]
frame = src[src.index("static void s3706_log_stats"):src.index("static irqreturn_t")]

stub = r"""
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint64_t u64;
#define ARRAY_SIZE(x) (sizeof(x)/sizeof((x)[0]))
#define BIT(x) (1ul<<(x))
#define GENMASK(h,l) (BIT((h)+1)-BIT(l))
#define fls(v) (32-__builtin_clz((unsigned)(v)))
#define hweight_long(v) __builtin_popcountl(v)
#define for_each_set_bit(i,p,n) for(i=0;i<n;i++) if(*(p)&BIT(i))
#define get_unaligned_le16(p) ((p)[0]|((p)[1]<<8))
#define dev_info(...) ((void)0)
#define MT_TOOL_FINGER 0
enum {ABS_MT_POSITION_X,ABS_MT_POSITION_Y,ABS_MT_PRESSURE};
struct s3706 {
	int input;
	bool contact_seen;
	bool strict_identity;
	unsigned int slots;
	unsigned int max_x;
	unsigned int max_y;
	unsigned int max_contacts;
	unsigned long reported_slots;
	u64 frames;
	u64 releases;
};
static u8 regs[256][80] = {
	[0xdd]={73,0,19,8}, [0xe3]={42,33,13,6},
	[0xe9]={34,0,12,0}, [19]={55,4,95,9}, [12]={204,24,48,19}
};
static int fail=-1, writes, slots, slot, events[10][3], syncs;
static int s3706_read(struct s3706 *ts,u8 reg,u8 *buf,int n)
{
	assert(n>0 && n<=80);
	if (reg==fail)
		return -EIO;
	memcpy(buf,regs[reg],n);
	return 0;
}
static int s3706_write(struct s3706 *ts,u8 reg,u8 v)
{
	assert((reg==255&&v==0)||(reg==13&&v==128)||(reg==14&&v==4));
	writes++;
	return 0;
}
static void input_mt_slot(int d,int i)
{
	assert(i>=0&&i<10);
	slot=i;
}
static void input_mt_report_slot_state(int d,int t,bool a)
{
	assert(a);
	slots |= 1<<slot;
}
static void input_report_abs(int d,int axis,int val)
{
	events[slot][axis]=val;
}
static void s3706_sync(struct s3706 *ts)
{
	syncs++;
}
"""

tests = r"""
int main(void)
{
	struct s3706 ts={0};
	ts.slots=10;
	ts.max_x=1079;
	ts.max_y=2399;
	int checks[]={221,227,233,19,12};

	/* Strict known-board checks cover every documented identity gate. */
	ts.strict_identity=true;
	for (int i=0;i<5;i++) {
		writes=0;
		regs[checks[i]][0]^=1;
		assert(s3706_configure(&ts)==-ENODEV && writes==1);
		regs[checks[i]][0]^=1;
	}

	/* Generic boards can use non-strict bring-up and remain usable. */
	ts.strict_identity=false;
	for (int i=0;i<5;i++) {
		writes=0;
		regs[checks[i]][0]^=1;
		assert(!s3706_configure(&ts));
		regs[checks[i]][0]^=1;
	}

	ts.strict_identity=true;
	writes=0;
	regs[6][0]=64;
	assert(s3706_configure(&ts)==-EIO && writes==1);
	regs[6][0]=0;
	writes=0;
	assert(!s3706_configure(&ts) && writes==3);

	/* Empty, one-finger, maximum coordinate, invalid object, I/O error,
	 * ten-slot, and release-frame cases. */
	assert(!s3706_frame(&ts) && !syncs);
	regs[6][1]=4;
	regs[11][0]=1;
	regs[11][1]=254;
	regs[8][0]=1;
	regs[8][72]=1;
	regs[8][73]=55;
	regs[8][74]=4;
	regs[8][75]=95;
	regs[8][76]=9;
	regs[8][77]=117;
	assert(!s3706_frame(&ts) && slots==513 && syncs==1 && ts.contact_seen);
	assert(ts.frames==1 && ts.max_contacts==2 && ts.releases==0);
	assert(ts.reported_slots==513);
	assert(events[9][0]==1079 && events[9][1]==2399 && events[9][2]==117);

	slots=0;
	regs[8][73]++;
	regs[8][0]=0;
	assert(!s3706_frame(&ts) && slots==0 && syncs==2);
	assert(ts.frames==2 && ts.max_contacts==2 && ts.releases==2);
	assert(ts.reported_slots==0);

	fail=8;
	assert(s3706_frame(&ts)==-EIO);
	fail=-1;
	s3706_release_slots(&ts);
	assert(syncs==3 && ts.releases==2);
	regs[11][0]=regs[11][1]=0;
	assert(!s3706_frame(&ts) && syncs==4);
	assert(ts.frames==3 && ts.releases==2);

	for (int i=0;i<10;i++) {
		regs[8][8*i]=1;
		regs[8][8*i+1]=0;
	}
	regs[11][0]=255;
	regs[11][1]=3;
	assert(!s3706_frame(&ts) && slots==1023 && syncs==5);
	assert(ts.frames==4 && ts.max_contacts==10 && ts.releases==2);

	fail=8;
	assert(s3706_frame(&ts)==-EIO);
	fail=-1;
	s3706_release_slots(&ts);
	assert(syncs==6 && ts.reported_slots==0 && ts.releases==12);

	/* Out-of-range and zero-object records must not leak input state. */
	regs[11][0]=1;
	regs[11][1]=4;
	regs[8][1]=0x38;
	regs[8][2]=0x04;
	regs[8][3]=0x60;
	regs[8][4]=0x09;
	assert(!s3706_frame(&ts) && syncs==7);
	assert(ts.frames==5 && ts.max_contacts==10 && ts.releases==12);

	regs[8][1]=regs[8][2]=regs[8][3]=regs[8][4]=0;
	regs[11][0]=255;
	regs[11][1]=3;
	assert(!s3706_frame(&ts) && ts.reported_slots==1023);
	s3706_release_slots(&ts);
	assert(syncs==9 && ts.releases==22 && ts.reported_slots==0);

	puts("PASS: identity, status, I2C, empty/sparse/ten-slot, bounds, frame/release counters and error/suspend flush");
	return 0;
}
"""

with tempfile.TemporaryDirectory() as tmp:
    exe = str(Path(tmp) / "s3706-test")
    subprocess.run(
        ["gcc", "-Wall", "-Werror", "-fsanitize=undefined",
         "-x", "c", "-o", exe, "-"],
        input=stub + head + conf + frame + tests,
        text=True,
        check=True,
    )
    subprocess.run([exe], check=True)

init = Path("tools/rmx1931/init").read_text()
start = init.index("$bb awk '") + len("$bb awk '")
end = init.index("')", start)
awk_program = init[start:end]
log = """\
[ 1.0] S3706 contact detected
[ 1.1] S3706 stats frames=5 max_contacts=2 releases=0
[ 1.2] S3706 stats frames=42 max_contacts=3 releases=7
"""
result = subprocess.run(
    ["busybox", "awk", awk_program],
    input=log,
    text=True,
    capture_output=True,
    check=True,
).stdout.strip()
detail, separator, compact = result.partition("|")
assert separator, result
assert detail == (
    "contact=seen fault=none frames=42 max_contacts=3 releases=7"
), detail
assert compact == "c=seen e=none n=42 m=3 r=7", compact
print("PASS: init exports aggregate touch statistics without coordinates")

split_start = init.index("\n\tcompact=${report#*|}") + 1
split_end = init.index("\n\tsummary=", split_start)
split_script = init[split_start:split_end]
split_result = subprocess.run(
    ["bash", "-c", split_script + '\nprintf \'%s\\n%s\' "$report" "$compact"'],
    env={"report": result},
    text=True,
    capture_output=True,
    check=True,
).stdout.splitlines()
assert split_result == [detail, compact], split_result

snapshot_start = init.index('\t\tsnapshot="')
snapshot_end = init.index("\n\t\tprintf '%.126s'", snapshot_start)
snapshot_script = 'stage_stamp() { echo 24.00; }\n' + init[snapshot_start:snapshot_end]
long_counters = "18446744073709551615"
env = {
    "boot_stage": "init-complete",
    "serial": "waiting",
    "pstore": "empty",
    "disks": "6",
    "summary": (
        "ufs=bound disks=6 i2c=bound sensor=bound touch=present "
        f"contact=unseen fault=startup frames={long_counters} "
        f"max_contacts=10 releases={long_counters}"
    ),
    "ufs": "bound",
    "sensor": "bound",
    "input": "present",
    "compact": (
        f"c=unseen e=startup n={long_counters} "
        f"m=10 r={long_counters}"
    ),
}
snapshot = subprocess.run(
    ["bash", "-c", snapshot_script + '\nprintf \'%.126s\' "$snapshot"'],
    env=env,
    text=True,
    capture_output=True,
    check=True,
).stdout.strip()
assert len(snapshot) <= 126, snapshot
assert snapshot.endswith("return=90s"), snapshot
assert "stage=init-complete t=24.00 acm=waiting" in snapshot, snapshot
env.update(ufs="unbound", sensor="unbound", input="absent",
           panel="light:ready:-4095 name=msm-kmsdrmfb")
snapshot = subprocess.check_output(
    ["busybox", "ash", "-c", snapshot_script + '\necho "$snapshot"'],
    env=env, text=True).strip()
assert len(snapshot) <= 126 and snapshot.endswith(" p=light:ready:-4095 return=90s"), snapshot
assert env["compact"] in snapshot, snapshot
print("PASS: worst-case USB snapshot stays within 126 characters and keeps return marker")
PY
