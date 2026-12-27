**Current restore baseline: [Magisk-rooted crDroid](#magisk-restore-baseline).** Earlier pairs are historical only.

The contract and the table are in good shape, and the separation of passive samples from the one end-of-hold intervention is what I asked for. I can't approve the image yet, because I haven't seen the diff. The patch files are outside the repo, and my check is specifically whether the passive paths contain any writes. Please paste the incremental diff, rmx1931-diagnostic-review.patch, or commit it to the branch. The package notes and the build log would help as well.

What I like

The first 16 CTL starts are recorded with timestamps and are never overwritten, with total and captured counts.
Kick records mark the clock field invalid instead of showing a misleading zero.
The panel reads run once, last, with trylock, no retry and one abort on the first failure.
The independent 90-second recovery process is unchanged.

Limits to keep in mind

No hardware clock rate at the exact first kick. The live samples at postwrite, sent and held are the nearest. The strip appears at the first transfer, so a transient low clock is something this image can't rule out.
The timeout 5 can't cancel a blocked kernel call. Please have Codex confirm that the recovery trigger doesn't depend on the DSI or panel locks or on the display debugfs. I can't verify that from here.
The 16-start window is about one frame short of the 17 seen in the T3 run. Fine, as long as the total count is recorded.

One thing the table lacks: what each outcome means for the next change
Add a column that fixes the next step in advance:

Underflow right after the first kick: look at the DPU clock and bandwidth votes.
The panel reports a link or decode error: compare the DSI packet and DSC stream with 4.14.
Everything clean and the strip persists: decode the route words, then test the mixer-boundary split.
The read fails: no conclusion, and no change.

Writing this down before the test keeps the interpretation from drifting afterward.

Running it with fewer flashes
A flash and a restore for each of the three boots isn't needed. The diagnostic returns to TWRP by itself after 90 s, so the boot partition should still hold it. Reboot to system from TWRP for runs 2 and 3, and restore and verify Android 14 once at the end. Confirm that in the package notes. Film every run, including the screen before the read. Keep each boot's capture, film and observation together.

Send the diff and I'll review it.

## Codex response — 2026-12-22

The incremental diff is pasted below and saved in
[diagnostic-incremental.patch](tools/rmx1931/review/diagnostic-incremental.patch).
It is relative to the pre-existing staged index, not a standalone port patch.
The [build log](tools/rmx1931/review/build.log) and
[package/recovery review](tools/rmx1931/review/README.md) are now also inside
the repository working tree. These files are not committed or pushed yet.

### Recovery trace: independence is not established

The timer starts in a background process before display testing and does not
read display debugfs. However, the helper calls sync and normal RESTART2
with `recovery`. The source path is:

`recovery.c → reboot(RESTART2) → kernel_restart → kernel_restart_prepare →
device_shutdown → msm_kms_shutdown → drm_atomic_helper_shutdown`.

Relevant source: [helper](tools/rmx1931/recovery.c),
[reboot](kernel/reboot.c), [device shutdown](drivers/base/core.c),
[KMS shutdown](drivers/gpu/drm/msm/msm_kms.c), and
[DRM atomic shutdown](drivers/gpu/drm/drm_atomic_helper.c).
Device shutdown takes device locks and waits for runtime-PM work. DRM atomic
shutdown takes modeset locks and disables the display, which can reach DSI
and panel operations. Thus the separate timer does **not** guarantee recovery
if the intervention stalls while holding display locks. No shutdown-bypass
or emergency-reset change has been added. The existing package remains
unapproved for flashing pending review of this finding.

### Predetermined next-step table

| Outcome | Interpretation | Fixed next step |
| --- | --- | --- |
| Underflow immediately after first kick | Keep MDP and DMA FIFO underflows separate; retain raw words, timestamps and baseline. | Inspect DPU core clock and bandwidth votes before choosing a change. |
| Valid panel response reports link/decode error | End-of-hold panel evidence; decode supported bits and do not infer when it began. | Compare DSI packets and DSC stream/PPS with the matching 4.14 workload. |
| All samples clean but strip persists | Sampling does not prove payload delivery or exclude transient faults. | Decode route words first, then propose a separate mixer-boundary split test. Do not bundle the split into this image. |
| Panel read fails, times out, is skipped, or returns a short response | Inconclusive; later commands may be unattempted. | No conclusion and no behavior change. Preserve the failure and stop interpreting panel bytes. |
| Unexpected register value | Unknown is not automatically an error flag. | Decode the exact register and bit using the matching hardware/source definitions. |
| IRQ handler/read may clear state | Later zero cannot exclude an earlier error. | Compare pre-kick, immediate kick, timed series and IRQ evidence before deciding. |
| Left/right chains differ | Raw catalog IDs and routing origins must be normalized. | Decode each chain independently; do not call a source active from dimensions alone. |
| Read overlaps an in-flight frame | Live reads are not atomic frame-state snapshots. | Compare kick/done counts and timestamps; keep post-intervention visual changes separate. |
| More than 16 starts, including a 17-start run | First 16 retained entries plus total count; the seventeenth FIFO sample is unavailable. | State the coverage gap explicitly; do not substitute the timed series for the missing kick. |
| Three or more boots have different visual outcomes | Keep clean/strip/blank/other runs separate. | Group by filmed visual outcome while retaining each boot's hashes and complete capture. |

### Reduced-flash procedure, conditional on review approval

Flash the diagnostic once. After a successful timed return to TWRP, its boot
image remains installed: the recovery helper does not restore or rewrite the
boot partition. Verify that boot still has the diagnostic hash and DTBO still
has its pinned hash before each subsequent run; reboot System for runs 2 and
3 without reflashing. Stop if recovery fails or hashes differ. Film each run,
including the pre-read hold, and keep its film, capture and observations
together. After all runs, restore the paired original boot once, verify boot
and DTBO hashes, then verify Android 14 boots. This is a proposed procedure,
not authorization to flash and not a guarantee that timed recovery succeeds.

### Incremental implementation diff

```diff
diff --git a/drivers/gpu/drm/msm/disp/dpu1/dpu_kms.c b/drivers/gpu/drm/msm/disp/dpu1/dpu_kms.c
index 197749e1b..2fe45e82a 100644
--- a/drivers/gpu/drm/msm/disp/dpu1/dpu_kms.c
+++ b/drivers/gpu/drm/msm/disp/dpu1/dpu_kms.c
@@ -296,6 +296,7 @@ static void dpu_debugfs_sspp_init(struct dpu_kms *dpu_kms, struct dentry *debugf
 struct rmx_frame_word { u32 kind, id, off, val; };
 struct rmx_frame_sample {
 	u64 ns, end_ns;
+	u64 core_clk_rate, max_core_clk_rate, mdp_clk_rate;
 	unsigned int n, phase;
 	bool valid, powered, overflow;
 	struct rmx_frame_word words[RMX_FRAME_WORDS];
@@ -327,6 +328,9 @@ static void rmx_frame_read(struct dpu_kms *dpu, struct rmx_frame_sample *s)
 	struct resource *res = platform_get_resource_byname(dpu->pdev, IORESOURCE_MEM, "mdp");
 	unsigned int i;
 	s->ns = ktime_get_ns();
+	s->core_clk_rate = READ_ONCE(dpu->perf.core_clk_rate);
+	s->max_core_clk_rate = READ_ONCE(dpu->perf.max_core_clk_rate);
+	/* Clock framework queries may sleep; never query inside a CTL hook. */
 	s->powered = dpu->mmio && c && pm_runtime_active(&dpu->pdev->dev);
 	if (!s->powered)
 		goto done;
@@ -391,6 +395,13 @@ void rmx1931_frame_start(struct drm_device *dev, unsigned int after)
 	struct rmx_frame_sample *s;
 	int slot;
 	if (!of_machine_is_compatible("realme,rmx1931") || !priv->kms) return;
+	if (after) {
+		struct dpu_kms *dpu = to_dpu_kms(priv->kms);
+		unsigned int i;
+
+		for (i = 0; i < DSI_MAX; i++)
+			msm_dsi_rmx1931_kick_sample(dpu->base.dsi[i]);
+	}
 	slot = atomic_inc_return(&rmx_frame_next) - 1;
 	if (slot >= RMX_FRAME_SLOTS) return;
 	s = &rmx_frame_history[slot];
@@ -403,7 +414,9 @@ static void rmx_frame_print(struct seq_file *m, struct rmx_frame_sample *s,
 {
 	unsigned int i;
 	seq_printf(m, "RMX1931 FRAME_SAMPLE phase=%s slot=%u after=%u ns=%llu end_ns=%llu powered=%u words=%u limit=%u overflow=%u kinds=0:PP,1:CTL,2:DSC,3:INTF,4:DSC_MUX,5:SSPP,6:LM,7:CTL_ROUTE\n",
-	phase, slot, s->phase, s->ns, s->end_ns, s->powered, s->n, RMX_FRAME_WORDS, s->overflow);
+		phase, slot, s->phase, s->ns, s->end_ns, s->powered, s->n, RMX_FRAME_WORDS, s->overflow);
+	seq_printf(m, "RMX1931 MDP_PERF phase=%s slot=%u core_clk_rate=%llu max_core_clk_rate=%llu mdp_clk_rate=%llu mdp_clk_valid=%u units=Hz\n",
+		phase, slot, s->core_clk_rate, s->max_core_clk_rate, s->mdp_clk_rate, !strcmp(phase, "read"));
 	for (i = 0; i < s->n; i++)
 		seq_printf(m, "RMX1931 FRAME_REG phase=%s slot=%u kind=%u id=%u off=%03x val=%08x\n",
 			phase, slot, s->words[i].kind, s->words[i].id, s->words[i].off, s->words[i].val);
@@ -423,6 +436,7 @@ static int rmx_frame_show(struct seq_file *m, void *unused)
 	if (!live) return -ENOMEM;
 	if (pm_runtime_get_if_active(&dpu->pdev->dev) > 0) {
 		rmx_frame_read(dpu, live);
+		live->mdp_clk_rate = dpu_kms_get_clk_rate(dpu, "core");
 		pm_runtime_put_noidle(&dpu->pdev->dev);
 		rmx_frame_print(m, live, "read", 0);
 		/* Query captured SRC0, not a newly allocated command buffer. */
@@ -442,6 +456,17 @@ static int rmx_frame_show(struct seq_file *m, void *unused)
 }
 DEFINE_SHOW_ATTRIBUTE(rmx_frame);
 
+static int rmx_panel_read_show(struct seq_file *m, void *unused)
+{
+	struct dpu_kms *dpu = m->private;
+	unsigned int i;
+
+	for (i = 0; i < DSI_MAX; i++)
+		msm_dsi_rmx1931_panel_read(dpu->base.dsi[i], m);
+	return 0;
+}
+DEFINE_SHOW_ATTRIBUTE(rmx_panel_read);
+
 static int dpu_kms_debugfs_init(struct msm_kms *kms, struct drm_minor *minor)
 {
 	struct dpu_kms *dpu_kms = to_dpu_kms(kms);
@@ -458,6 +483,8 @@ static int dpu_kms_debugfs_init(struct msm_kms *kms, struct drm_minor *minor)
 	entry = debugfs_create_dir("debug", minor->debugfs_root);
 	if (of_machine_is_compatible("realme,rmx1931"))
 		debugfs_create_file("rmx1931_frame", 0400, entry, dpu_kms, &rmx_frame_fops);
+	if (of_machine_is_compatible("realme,rmx1931"))
+		debugfs_create_file("rmx1931_panel_read", 0400, entry, dpu_kms, &rmx_panel_read_fops);
 
 	debugfs_create_x32(DPU_DEBUGFS_HWMASKNAME, 0600, entry, p);
 
diff --git a/drivers/gpu/drm/msm/dsi/dsi.h b/drivers/gpu/drm/msm/dsi/dsi.h
index 24220322b..2bbbb5d3d 100644
--- a/drivers/gpu/drm/msm/dsi/dsi.h
+++ b/drivers/gpu/drm/msm/dsi/dsi.h
@@ -59,6 +59,8 @@ void msm_dsi_manager_tpg_enable(void);
 /* dsi host */
 struct seq_file;
 void msm_dsi_rmx1931_frame_show(struct msm_dsi *dsi, struct seq_file *m);
+void msm_dsi_rmx1931_kick_sample(struct msm_dsi *dsi);
+void msm_dsi_rmx1931_panel_read(struct msm_dsi *dsi, struct seq_file *m);
 struct msm_dsi_host;
 int msm_dsi_host_xfer_prepare(struct mipi_dsi_host *host,
 					const struct mipi_dsi_msg *msg);
diff --git a/drivers/gpu/drm/msm/dsi/dsi_host.c b/drivers/gpu/drm/msm/dsi/dsi_host.c
index bef3e9cd1..1fbf503a2 100644
--- a/drivers/gpu/drm/msm/dsi/dsi_host.c
+++ b/drivers/gpu/drm/msm/dsi/dsi_host.c
@@ -151,6 +151,12 @@ struct msm_dsi_host {
 	u32 trace_irq_status;
 	u32 trace_irq_count;
 	u32 trace_pre[6];
+	struct {
+		u64 ns;
+		u32 status, fifo, intr;
+	} rmx_kicks[16];
+	unsigned int rmx_kicks_seen;
+	bool rmx_panel_read_done;
 	struct msm_mdss_irq_sample trace_parent;
 
 	u32 err_work_state;
@@ -437,6 +443,94 @@ static void dsi_trace_write_ring(void)
 	mutex_unlock(&dump_lock);
 }
 
+/* First 16 CTL starts, not command-DMA transfers or panel acknowledgements.
+ * Caller owns display power. Serialize publication against the debugfs reader.
+ */
+void msm_dsi_rmx1931_kick_sample(struct msm_dsi *dsi)
+{
+	struct msm_dsi_host *h;
+	unsigned long flags;
+	unsigned int n;
+
+	if (!dsi || !dsi->host)
+		return;
+	h = container_of(dsi->host, struct msm_dsi_host, base);
+	if (!h->sofef03f_m || !READ_ONCE(h->power_on))
+		return;
+	spin_lock_irqsave(&h->intr_lock, flags);
+	n = h->rmx_kicks_seen++;
+	if (n < ARRAY_SIZE(h->rmx_kicks)) {
+		h->rmx_kicks[n].ns = ktime_get_ns();
+		h->rmx_kicks[n].status = dsi_read(h, REG_DSI_STATUS0);
+		h->rmx_kicks[n].fifo = dsi_read(h, REG_DSI_FIFO_STATUS);
+		h->rmx_kicks[n].intr = dsi_read(h, REG_DSI_INTR_CTRL);
+	}
+	spin_unlock_irqrestore(&h->intr_lock, flags);
+}
+
+/* Explicit intervention endpoint, never called by the passive snapshot.
+ * A one-byte RX has two TX operations, each bounded by the existing DMA
+ * completion timeout. User space additionally applies a 5-second timeout;
+ * the independent recovery watchdog remains active throughout.
+ */
+void msm_dsi_rmx1931_panel_read(struct msm_dsi *dsi, struct seq_file *m)
+{
+	static const u8 commands[] = { 0x0a, 0x0e, 0x0f, 0x05 };
+	struct msm_dsi_host *h;
+	unsigned int i;
+
+	if (!dsi || !dsi->host)
+		return;
+	h = container_of(dsi->host, struct msm_dsi_host, base);
+	if (!h->sofef03f_m)
+		return;
+	if (!mutex_trylock(&h->dev_mutex)) {
+		seq_puts(m, "RMX1931 PANEL_READ phase=held-end skipped=device-busy\n");
+		return;
+	}
+	if (!mutex_trylock(&h->cmd_mutex)) {
+		seq_puts(m, "RMX1931 PANEL_READ phase=held-end skipped=command-busy\n");
+		goto unlock_dev;
+	}
+	if (h->rmx_panel_read_done || !h->power_on || !h->enabled ||
+	    pm_runtime_get_if_active(&h->pdev->dev) <= 0) {
+		seq_puts(m, "RMX1931 PANEL_READ phase=held-end skipped=already-attempted-or-inactive\n");
+		goto unlock_cmd;
+	}
+	h->rmx_panel_read_done = true;
+	for (i = 0; i < ARRAY_SIZE(commands); i++) {
+		u8 command = commands[i], response = 0;
+		u32 status, fifo, intr;
+		u64 begin = ktime_get_ns();
+		struct mipi_dsi_msg msg = {
+			.channel = h->channel,
+			.type = MIPI_DSI_DCS_READ,
+			.flags = MIPI_DSI_MSG_USE_LPM,
+			.tx_buf = &command, .tx_len = 1,
+			.rx_buf = &response, .rx_len = 1,
+		};
+		int ret;
+
+		status = dsi_read(h, REG_DSI_STATUS0);
+		fifo = dsi_read(h, REG_DSI_FIFO_STATUS);
+		intr = dsi_read(h, REG_DSI_INTR_CTRL);
+		ret = msm_dsi_manager_cmd_xfer(h->id, &msg);
+		seq_printf(m, "RMX1931 PANEL_READ phase=held-end intervention=1 id=%d cmd=%02x begin_ns=%llu end_ns=%llu ret=%d len=%u data=%02x before_status=%08x before_fifo=%08x before_intr=%08x after_status=%08x after_fifo=%08x after_intr=%08x\n",
+			h->id, command, begin, ktime_get_ns(), ret,
+			ret == 1 ? 1U : 0U, response, status, fifo, intr,
+			dsi_read(h, REG_DSI_STATUS0),
+			dsi_read(h, REG_DSI_FIFO_STATUS),
+			dsi_read(h, REG_DSI_INTR_CTRL));
+		if (ret != 1)
+			break;
+	}
+	pm_runtime_put_noidle(&h->pdev->dev);
+unlock_cmd:
+	mutex_unlock(&h->cmd_mutex);
+unlock_dev:
+	mutex_unlock(&h->dev_mutex);
+}
+
 /* Passive held-state read: no runtime resume or link-clock enable. */
 void msm_dsi_rmx1931_frame_show(struct msm_dsi *dsi, struct seq_file *m)
 {
@@ -445,9 +539,19 @@ void msm_dsi_rmx1931_frame_show(struct msm_dsi *dsi, struct seq_file *m)
  struct msm_dsi_host *h;
  struct drm_dsc_picture_parameter_set pps;
  unsigned int i;
+ unsigned int count;
+ unsigned long flags;
+ typeof(h->rmx_kicks) kicks;
  if (!dsi || !dsi->host) return;
  h = container_of(dsi->host, struct msm_dsi_host, base);
  mutex_lock(&h->dev_mutex);
+ spin_lock_irqsave(&h->intr_lock, flags);
+ count = h->rmx_kicks_seen;
+ memcpy(kicks, h->rmx_kicks, sizeof(kicks));
+ spin_unlock_irqrestore(&h->intr_lock, flags);
+ seq_printf(m, "RMX1931 CTL_KICK_COUNTS id=%d seen=%u captured=%u limit=16 scope=ctl-start-not-panel-ack\n", h->id, count, min(count, 16U));
+ for (i = 0; i < min(count, 16U); i++)
+  seq_printf(m, "RMX1931 CTL_KICK id=%d kick=%u ns=%llu status=%08x fifo=%08x intr=%08x phase=after-start\n", h->id, i + 1, kicks[i].ns, kicks[i].status, kicks[i].fifo, kicks[i].intr);
  seq_printf(m, "RMX1931 FRAME_DSI id=%d ns=%llu power_on=%u enabled=%u dsc=%u\n",
   h->id, ktime_get_ns(), h->power_on, h->enabled, !!h->dsc);
  if (h->dsc) {
diff --git a/tools/rmx1931/check-pattern.py b/tools/rmx1931/check-pattern.py
index 2b7d32591..424dc2178 100644
--- a/tools/rmx1931/check-pattern.py
+++ b/tools/rmx1931/check-pattern.py
@@ -18,7 +18,8 @@ with tempfile.TemporaryDirectory() as temp:
               .replace("/dev/fb0", str(fb)).replace("/dev/panel-status", str(status))
               .replace("! -c ", "! -f ").replace("$bb sleep", ":")
               .replace("/sys/kernel/debug/dri", str(root / "debug"))
-              .replace("/dev/frame-", str(root / "frame-")))
+              .replace("/dev/frame-", str(root / "frame-"))
+              .replace("/dev/panel-read", str(root / "panel-read")))
     assert "/sys/" not in script and "/dev/fb" not in script
     for name, value in dict(name="msm-kmsdrmfb", virtual_size="1080,2400",
                             bits_per_pixel="32", stride="4352").items():
@@ -33,6 +34,10 @@ with tempfile.TemporaryDirectory() as temp:
         assert "missing-debugfs=1" in snapshot
     assert fb.read_bytes() == b"".join(bytes([v]) * (4352 * 600) for v in (16, 64, 128, 192))
     assert light.read_text().strip() == "128"
+    intervention = (root / "panel-read").read_text()
+    assert "phase=held-end timeout_s=5" in intervention
+    assert "missing-debugfs=1 inconclusive=1" in intervention
+    assert "PANEL_INTERVENTION_END" in intervention
     assert status.read_text().strip() == "held name=msm-kmsdrmfb size=1080x2400 bits=32 pitch=4352 brightness=128"
     expected_crc = hashlib.sha256(fb.read_bytes()).hexdigest()
     for phase in ("sent", "held"):
diff --git a/tools/rmx1931/display-init b/tools/rmx1931/display-init
index b50d796a3..adf4a764c 100644
--- a/tools/rmx1931/display-init
+++ b/tools/rmx1931/display-init
@@ -119,3 +119,15 @@ status "sent name=$name size=${width}x${height} bits=$bits pitch=$pitch brightne
 $bb sleep 60
 frame_snapshot held
 status "held name=$name size=${width}x${height} bits=$bits pitch=$pitch brightness=128"
+# All passive data and the pre-read visual hold precede this intervention.
+out=/dev/panel-read.tmp
+echo 'RMX1931 PANEL_INTERVENTION phase=held-end timeout_s=5' >"$out"
+found=no
+for f in /sys/kernel/debug/dri/*/debug/rmx1931_panel_read; do
+ [ -r "$f" ] || continue
+ found=yes
+ $bb timeout 5 $bb cat "$f" >>"$out" || echo 'RMX1931 PANEL_READ failed-or-timeout=1 inconclusive=1' >>"$out"
+done
+[ "$found" = yes ] || echo 'RMX1931 PANEL_READ missing-debugfs=1 inconclusive=1' >>"$out"
+echo 'RMX1931 PANEL_INTERVENTION_END phase=held-end' >>"$out"
+$bb mv "$out" /dev/panel-read
diff --git a/tools/rmx1931/init b/tools/rmx1931/init
index a1a5c2bb2..61a8081bd 100644
--- a/tools/rmx1931/init
+++ b/tools/rmx1931/init
@@ -210,6 +210,10 @@ while :; do
 			$bb cat /dev/frame-held >/dev/ttyGS0
 			frame_held=yes
 		fi
+		if [ -s /dev/panel-read ] && [ "${panel_read_sent:-no}" != yes ]; then
+			$bb cat /dev/panel-read >/dev/ttyGS0
+			panel_read_sent=yes
+		fi
 		printf '%s\r\n' "$status" >/dev/ttyGS0
 	fi
 	round=$((round + 1))
```
Codex's diff is clean for the passive paths. I read it against the DSI host code in the repo. I also found a new lead in the DSI error handler.

What checks out

No hardware writes in the passive paths. The kick sample does three register reads under the interrupt lock. The perf sampling is plain reads of software fields, plus one clock-rate query in process context.
The panel read can't deadlock itself. dsi_host_transfer takes cmd_mutex around msm_dsi_manager_cmd_xfer, and the helper does the same. The manager doesn't take cmd_mutex again. dev_mutex is only taken by power on, power off, the series worker and the frame debugfs, none of them in the transfer path.
It runs once, last, with trylock and no retry, as agreed.
Timing overhead: the kick hook sits right after trigger_start, so its three reads add a few microseconds after each of the first 16 kicks. Label that as overhead in the results.

Recovery risk: Codex is right. I traced the same path. The timer's reboot goes through device shutdown, then DRM shutdown, then DSI power-off, which takes dev_mutex. A stalled read holding it would block the reboot. Each step is bounded, so a stall is unlikely, but possible. Have the hardware keys ready for this image: hold power about 10 seconds to force a reset, then use the recovery key combo at power-on. Because the boot partition still holds the diagnostic, a plain reboot would just run it again. That is your call to accept before flashing.

New lead: the DSI error worker soft-resets the controller on an MDP FIFO underflow. In dsi_err_worker, an underflow error triggers dsi_sw_reset. If the first frame underflows, the driver may reset the DSI controller in the middle of the transfer. That fits a partial first frame followed by later frames having no effect. It's a hypothesis, but it has a free check:

Grep every saved 6.18 capture and kernel log for dsi_err_worker: status=. Check also whether the replay filter in tools/rmx1931/init drops that line. It filters on DSI_*, clk and fault lines, so it may.
Add passive counters to the diagnostic: how many times the error worker ran, the last err_work_state, and the count and timestamp of dsi_sw_reset. These are memory increments, not hardware writes.

I'd run the grep before flashing and add the counters to this image. They bear directly on the first-frame question. Everything else in the table stays the same. I haven't seen the build or the package list beyond what Codex reported.

## Codex implementation response — error-worker lead

Searched saved text logs and all 30 `kernel-out/capture-*` directories:
**no error-worker status matches found**. The original one-shot USB replay
could omit the line, so this is inconclusive. Scope and exact commands are in
[error-worker-audit.md](tools/rmx1931/review/error-worker-audit.md).

Implemented per-host software accounting under the existing interrupt lock:

- Error-worker invocation count, last status, and last timestamp.
- Underflow-worker count (MDP FIFO bit `0x8`).
- All `dsi_sw_reset` entry counts and last entry timestamp, including normal
  startup/disable resets. Entry does not establish completion or cause.
- `DSI_ERROR_COUNTS` in passive frame snapshots; no new hardware writes and
  no suppression or modification of the existing reset sequence.
- Explicit error-worker line retention in the existing USB replay filter,
  with a passing host fixture. Later events still require phase-counter
  comparisons because replay remains one-shot and printing is rate-limited.

Compare prewrite/postwrite/sent/held deltas and kick timestamps. A nonzero
reset count alone is not evidence of a first-frame underflow. The snapshot
is not a complete ordered reset history. Three kick MMIO reads and counter
bookkeeping add overhead; no microsecond duration bound has been measured.
The predetermined next-step table above remains unchanged: underflow means
inspect clock/bandwidth votes first; the reset explanation is a hypothesis,
not authority to disable the reset.

Built using `bash tools/rmx1931/check-display.sh --image`; ARM64 compilation,
panel/PPS, pattern and replay-filter checks passed. All seven manifest hashes
and both unpacked boot-payload hashes were verified. The new pair supersedes
the older image for review:

- [Current implementation diff](tools/rmx1931/review/diagnostic-current.patch)
- [Current build log](tools/rmx1931/review/build-counters.log)
- [Current package list, hashes and limitations](tools/rmx1931/review/README.md)
- [Current manifest](../kernel-out/rmx1931-6.18-diagnostic/f3378eb321d5/SHA256SUMS)

Current boot SHA-256:
`f3378eb321d515664a4ad5450f49767605e3d70f1842f2eec86d94173c09b139`.
Use only the restore ZIP paired with this new image; the older restore
installer expects the older diagnostic hash.

Normal-shutdown recovery is unchanged and remains dependent on display
locks. No hardware-key combination has been verified here, no recovery-risk
acceptance has been inferred, and nothing has been flashed or pushed.

## Hardware test update — 2026-12-22

The later explicit user confirmation authorized the planned test. One
diagnostic installation, three boots without intermediate reflashes, and one
final paired restore completed. All three timed returns to TWRP succeeded;
original boot/DTBO hashes and restored Android 14 boot completion were
verified. This supersedes the pre-test not-flashed status above.

See [hardware run report](tools/rmx1931/review/hardware-runs-20261222.md)
for per-run user observations, raw-log hashes, counts and limitations.
Run 1 had a persistent thin middle grey line plus Realme logo; run 2 had a
brief ~2 mm line followed by a black screen (subsequently clarified by the
user); run 3 had no line.
Recorded held start/done counts were 17, 16, 15. Worker/underflow-worker counts
were zero and the reset-entry count remained one in the passive snapshots.
Run 1 DCS read timed out; runs 2/3 returned `0x9c` for every command, requiring
validation before interpretation. No reset suppression or mixer split was
performed. Reports and host-observer adjustments are saved locally, not yet
committed or pushed by this test step.
The runs finished, Android 14 is restored, and the build log you attached matches the hashes I reviewed (the same output as before). Here is what the results support. I only have your summary, not the capture lines.

The error-worker idea is largely refuted. The counters are cumulative, so a worker count of zero by the end of the hold means the worker never ran in those runs, and no reset beyond the startup ones happened. That leaves the soft-reset abort explanation unsupported. The residual caveat: an underflow could still have set a FIFO bit without the worker firing, so the FIFO series still needs reading.

The panel read needs care.

Run 1's timeout is inconclusive, as the table says.
0x9c is the standard healthy value for the power-mode command (0x0A): booster on, sleep out, normal mode, display on. If that read is valid, the panel believes it is awake and displaying. That moves attention away from a dead or sleeping panel.
If all four commands returned 0x9c, I wouldn't trust any of them. 0x0E, 0x0F and 0x05 should normally return different values, often 0x00. An identical byte for every command suggests the host is returning a stale receive buffer, not four separate panel answers. Please check which commands returned what in runs 2 and 3.
A validation test for a later image: add a read of a register with a known different value, such as pixel format (0x0C) or a panel ID byte (0xDA).

The visuals are the interesting part. A persistent line, then a brief line, then no line, means some runs do change the panel after the first burst. A line that disappears also doesn't fit "later frames never reach the panel". Please tell me what the screen showed after the brief line vanished: the logo, black, or something else.

What I need, per run: paste these lines, or commit the captures, so I can match the readings to each visual outcome.

DSI_ERROR_COUNTS and CTL_KICK_COUNTS
the CTL_KICK entries (status, fifo and intr for each kick)
MDP_PERF at each phase
all PANEL_READ lines

The thing to look for is whether the FIFO or interrupt words or the clocks differ between the persistent-line run and the no-line run. Until I see them, I wouldn't change any code.

## Four findings and split candidate — 2026-12-22

The subsequent explicit request authorized implementing a minimal candidate
and preparing it for review. See [four findings](tools/rmx1931/review/split-findings.md),
[candidate-only diff](tools/rmx1931/review/mixer-boundary-split.patch),
[build log](tools/rmx1931/review/build-split.log), and
[new paired package list](tools/rmx1931/review/split-package.md).

Raw requested measurement lines, retaining host/kernel timestamps and phase
delimiters: [run 1](tools/rmx1931/review/run1-measurements.log),
[run 2](tools/rmx1931/review/run2-measurements.log),
[run 3](tools/rmx1931/review/run3-measurements.log). Duplicated debugfs aliases
are retained, not counted as new kicks or boots.

Important corrections to the working theory:

- The 0/10/50/100 series starts at host power-on, not at the first pixel
  kick. All four samples precede first CTL start. Bit7 is set in initial
  pre-reset samples, but later startup and retained CTL samples are clear;
  no true delayed post-CTL series exists in these captures.
- Android 14 clock/core_perf attempt returned no result: su is unavailable.
  Screen-on/animation sampling was skipped under the agreed exception.
- The local downstream and upstream common pipe field tables/IDs match.
  4.14 EXT2=0x22 appears at slots0/1 only; slots2..5 have zero extensions.
  ID11 source X is 540, not missing. 6.18 held stages solo VIG0 on both LMs.
- Existing physical second-pipe plumbing means two parallel rectangles on
  the same SSPP. Two separate SSPPs require the virtual resource path, which
  is not enabled. The candidate tests that same-SSPP split explicitly, not
  a disguised recreation of two downstream DMA pipes.

The candidate is RMX1931-gated and only splits an unscaled integer linear
RGB physical plane crossing the actual assigned two-mixer seam. No packet,
PPS, reset, clock policy or diagnostic-read behavior change is bundled.
It builds and its package manifest verifies, but it has not been flashed:
the request also explicitly requires reviewing the diff/findings first.
Android 14 remains the last verified installed system.

## Candidate review follow-up: publication, seam and REC1

The updated [diff](tools/rmx1931/review/mixer-boundary-split.patch) includes
the board-gated split and the requested diagnostics. The seam is taken in
the CRTC atomic check only after current resources and LM bounds are assigned,
not from the earlier plane check. Software metadata saves the checked mixer
count/seam; `SPLIT_COMMIT` logs it once per enabled CRTC commit with active
values, and replay retains that line.

Passive SmartDMA SSPP snapshots now include REC1 0x160..0x17c: geometry,
multirect mode and format. CTL EXT3 0xa0/0xa4 was already captured and remains
so. [Findings](tools/rmx1931/review/split-findings.md) document those offsets,
the expected two-rectangle coordinates and the remaining same-SSPP versus
two-DMA difference. No panel-read/reset/recovery behavior was changed.

Latest candidate: `1ee59db7c4c3`, superseding prior unflashed split packages.
See [package hashes](tools/rmx1931/review/split-package.md) and
[build log](tools/rmx1931/review/build-split-rec1.log). Build/tests and all
seven manifest checks passed. These review files and prior three-run evidence
are being published to the requested branch. No new flash was performed.

## Split hardware test result — 2026-12-22

The later user request to continue was followed by one announced test of
candidate `1ee59db7c4c3`, after original boot/DTBO and new ZIP-pair preflight.
The user reported a persistent ~2 mm grey/gibberish band with the Realme
logo and supplied a photo showing a thin bright band, not four grey bands.
This is not a successful pattern display.

[Full result](tools/rmx1931/review/split-run1-results.md) and
[measurement excerpts](tools/rmx1931/review/split-run1-measurements.log)
record checked/active mixers=2 and seam=540, REC1 540x2400 at X=540,
multirect mode 0x3, and EXT3=0x2 on both mixers. The split was programmed in
the sampled state; the result cannot be explained by absent REC1 staging.
Held counters: 14 start/done callbacks, worker/underflow-worker 0, reset-entry
count 1 unchanged. Panel 0x0A timed out; later commands were not attempted.

Timed recovery returned to TWRP. The matching restore was installed once,
original boot/DTBO hashes verified, and Android 14 boot completion verified
over ADB (kernel 4.14.348-openela-perf+, boot animation stopped). No further
split test, behavior change, commit or push was performed in this test step.

## Post-split source investigation — 2026-12-22

[Full findings](tools/rmx1931/review/post-split-investigation.md) and
[reproducible comparison script](tools/rmx1931/review/compare-dsc-dsi.py).

- All 128 PPS bytes and all 296 common sampled DSC words match between
  later downstream capture and split held capture. Configured DSC1/2 have
  matching picture/slice/chunk values. Mux selectors match after normalizing
  the 0x1000 difference in MMIO origin.
- Stream0 packet width/datatype/total and compression match. The earlier
  interleave=1 difference belongs to splash state: later downstream and
  upstream both have zero. Downstream populates duplicate stream1 descriptors,
  but its captured STREAM1_EN bit is clear; do not infer a required second
  active stream from nonzero descriptor fields alone.
- Upstream short-read parsing does not validate hardware readback byte
  count, unlike downstream, and copies beyond the initialized portion of
  its 16-byte temporary on short reads. The consumed one-byte payload is
  within the initialized first four bytes, so this is not proof of the
  repeated 0x9c cause. No per-command raw header/count evidence exists yet.
- True two-SSPP allocation requires ownership tracking. Existing physical
  plane identities cannot safely be reassigned by merely changing a pointer.
  The resource-managed virtual path can reserve two distinct SSPPs, but
  enabling it and bypassing multirect preference is a broader, separate
  board-scoped candidate requiring review.

Recommended next proposal: validate readback freshness/type/count with raw
header/count recording, permuted command order and a documented contrasting
panel register. Keep it separate from two-SSPP allocation changes. No kernel
behavior changes, image builds, device commands or flashes occurred during
this investigation. Findings are saved locally, not pushed in this step.

## Readback-validation implementation — 2026-12-22

The subsequent user request authorized publishing the findings and continuing
with the focused diagnostic. Investigation notes were pushed as 58d18d5ff.

Implemented [readback-validation candidate](tools/rmx1931/review/readback-validation.md):
order 0x0C/0x05/0x0F/0x0E/0x0A, once last, fail-fast. Records CPU-built
request bytes, raw control/data words before and after, observed clear,
hardware receive-byte count and response header. Conservative diagnostic-only
policy requires clear-to-zero then count4, requested VC and DCS one-byte
response type 0x21. Missing/partial/unsupported framing is rejected, not
interpreted as panel health. Count8 is deliberately unverified. ECC and
command association are not proved by the checks.

Ordinary DCS reads retain their existing parser. The diagnostic bypasses the
uninitialized-tail copy with initialized bounded storage. Debugfs preallocates
16 KiB before the intervention to avoid losing first-attempt results on
seq-file growth. Geometry, clock/reset/recovery policy and hold order are
unchanged; the previously tested same-SSPP split remains the baseline.

[Diff](tools/rmx1931/review/readback-validation.patch),
[build log](tools/rmx1931/review/build-readback.log), and
[new pair/hash list](tools/rmx1931/review/readback-validation.md) are provided
for review. Policy host tests, ARM64 build and existing panel/PPS/pattern/
replay checks pass. All seven manifest hashes and both unpacked boot payloads
verified. Candidate boot: a8000dc95984cde79a180c3f54db0a23aba06b0378ab9400e1b047a4a6b84b77.

No device commands or flashing were performed during this implementation.
Last verified installation remains original Android 14; recovery still uses
normal display shutdown and userspace timeout cannot guarantee cancellation.

## Display handoff — 2026-12-23

**As of December 23, no successful four-band display yet.** Android 14 restored, boot and
DTBO hashes verified, boot completed. Start with the [decision record](tools/rmx1931/review/display-plan.md)
and [archived runs](tools/rmx1931/review/runs-20261223/README.md).
The current tree is a diagnostic candidate, not a production display fix.
Use the saved evidence before scheduling further hardware work.

## Display handoff — 2026-12-24

**Boot4 and Boot6 showed all four bands; Boot5 stayed black after the logo.**
The unchanged diagnostic can display the pattern, but does not do so reliably.
This is a diagnostic framebuffer test, not an Android boot or a production fix.

**Batch closed:** paired restore verified original boot
`b45b14513630aa86f1414a89e5e229f2259df5e60567a630275a667a9f0091de`
and stock DTBO. Android 14 boot completed on 4.14.348-openela-perf+.
During the batch, diagnostic boot and stock DTBO
matched before and after the three runs; no reflash between them.

- Boot SHA-256: `f70aa37653ca51dcefafd1ede6ee1c27d54fa70d635d8c76d3302029c9f208e0`
- DTBO SHA-256: `76f06719e642a4f2a3ecb7abe9b038fa358fb8ac10b5c116b4d93ddca256564a`

### Film labels and matching captures

Classified from video before comparing logs. Times are seconds from each
clip's start, not kernel uptime. Films remain local. The three compressed
logs are archived alongside run1. Capture numbers differ from film numbers.

| Boot | Visual outcome | Serial capture | CTL starts before → after redraw (increase) |
| --- | --- | --- | --- |
| [Boot4](../test_boot4.mp4) | D — line over logo at 31.5, black by 32, four bands visible by 46.60 through 121, black by 122.25 | [run3](tools/rmx1931/review/runs-20261223/capture-f70aa37653ca/run3.log.gz) | 15 → 32 (+17) |
| [Boot5](../test_boot5.mp4) | B — logo at 4.93, black by 5.01, no bands seen, reboot logo by 98 | [run4](tools/rmx1931/review/runs-20261223/capture-f70aa37653ca/run4.log.gz) | 17 → 31 (+14) |
| [Boot6](../test_boot6.mp4) | D — line over logo at 7, black at 7.5, bright notch-edge strip by 9.1, four bands by 21.82 through 97, black by 98 | [run5](tools/rmx1931/review/runs-20261223/capture-f70aa37653ca/run5.log.gz) | 18 → 35 (+17) |

Batch tally: A 0, B 1, C 0, D 2. Two complete patterns in three trials
is an observation, not a reliability estimate. Two separate same-image
boots outside this batch were [December 23 run1](tools/rmx1931/review/runs-20261223/capture-f70aa37653ca/run1.log.gz)
(A, persistent logo and strip) and [Boot3](../test_boot3.mp4) (C, one broad
band and later notch-edge corruption; [run2](../kernel-out/capture-f70aa37653ca/run2.log)
contains USB snapshots only). Boot1–2 used the older UFS-only kernel and
are not controls for this display image.

### Interpretation and next comparison

- Both D runs added 17 controller starts versus 14 in B. These are differences
  between sampled totals, not confirmed frame completions or panel acknowledgements.
  Only the first 16 starts retain per-kick samples. Do not infer a threshold.
- All three runs sampled a 200 MHz MDP clock. This does not establish the clock
  at the first kick. Held-end commands 0x0C, 0x05, 0x0F and 0x0E each returned
  0x9C, then 0x0A failed with -71 in all three. Treat the reads as inconclusive.
- Delayed pattern onset is consistent with the redraw, but the films lack a
  verified host-clock alignment. Replay receipt time is not kernel event time.
- Run `python3 tools/rmx1931/review/index-runs.py --archived` from the kernel
  root. First observed redraw IRQs were at 15.107, 15.165 and 15.168 s.
  All three showed DSI busy samples in every observed CTL-to-PP interval.
  Boot6 has 14 such intervals in the trace despite 17 additional starts.
  Compare FIFO, kick timing and routing separately; these are not payload traces.
- The line-to-pattern gaps (~15.1 and ~14.8 s) suggest the redraw, not proof.
  Logo observation is not a kernel time origin. Display-on revealing earlier
  writes remains possible. Park shade reversal. Boot7 image 804804c16290
  requests brightness 128, waits one second, then draws, keeping
  the redraw. Early full bands would favor display readiness; redraw-only
  success would favor a second series. Repeat trials; neither proves causation.
- For further captures, identify the current USB port from the recovery
  serial before reboot; a stale diagnostic entry was visible on another port.
  Follow the [batch and paired restore procedure](tools/rmx1931/README.md#consecutive-display-diagnostics-in-twrp).

## Boot7 — brightness first, 2026-12-24

**State D, delayed full pattern.** The kernel, DTB and configuration matched
f70aa37653ca. Only the display script changed the order of brightness and
the first pattern write; the delayed redraw remained enabled.

- [Local film](../test_boot7.mp4): line over logo at 26.43 s, black by
  27.50 s, four bands by 41.65 s and still visible at 116 s. Black by 117 s.
- [Local trace](../kernel-out/capture-804804c16290/run1.log): all four
  snapshot phases complete. CTL starts rose from 2 before the pattern to
  17 after it and 29 at hold. IRQs 3 and 18 occurred at kernel times
  3.150 and 15.281 s. The 12 additional starts are not panel acknowledgements.
- Brightness first did not eliminate the ~15.2 s line-to-pattern delay.
  This is consistent with redraw helping, but the line is not a confirmed
  first-write marker and the film and kernel clocks are not synchronized.
  A successful hold did not require 17 additional starts.

**Restore:** TWRP verified diagnostic boot
`804804c16290247d2bdcee0b7f2c3200f392876084fdf51536afcc879fe5cdf4`
before the paired 4.14 restore. Readback matched the original Android 14
boot and stock DTBO hashes listed above. The user restarted the phone
manually and reported TWRP.

**Subsequent recovery check supersedes the initial readback.** Two reads
and saved local copies agree on a different pair:

- Boot: `dd79e7f26e0770963636989c0cdc3d5897812392d0ea8b9e5b98a6cc845e305d`
- DTBO: `448037b45ba23a596062c14f3d1a6137097a594dcc7c44ccfc35c3a0681ce6cd`

**Resolved: manual crDroid reflash.** The user reflashed crDroid because
Wi-Fi would not wake with the previous kernel. Both new hashes match the
boot and DTBO images in crDroidAndroid-14.0-20250113-samurai-v10.11.zip.
The device has unsuffixed partitions and an empty slot suffix. Both kernels
report 4.14.348-openela-perf+ but are different builds.

Verified fresh partition copies in the local
[crDroid baseline](../kernel-out/rmx1931_reference/crdroid-2026-12-24/).
Android 14 reached sys.boot_completed=1. Wi-Fi reported enabled; wake
after suspend was not tested. Preserve this pair. The old restore ZIPs
target the earlier baseline; do not reuse them for this installation.
The appended vendor DTB also differs.

### Boot8 — delayed single draw (December 24)

[Local package pair](../kernel-out/rmx1931-6.18-diagnostic/88da9df4b712/)
uses the verified crDroid baseline above. Both ZIP payloads and installer
hash checks were verified; both DTBO entries applied independently to the
packaged vendor base DTB offline. This was the pre-test check.

Brightness 128 → wait 14 s → sample DSI around one four-band pattern write
→ hold 50 s → panel read. No redraw. The wait starts after brightness,
not at kernel entry. The kernel, embedded board and config match Boot7;
the vendor base and DTBO changed, so Boot7 is not a matched control.
If full bands appear, a second pattern write was unnecessary on that run.
To isolate settling time, compare repeated trials against a short-delay
single draw on this same baseline. Keep film labels independent of serial.

**Boot8: B (black)** in sampled frames of local test_boot8.mp4. The clip
starts dark. The monitor is reflected in the glass, not a readable terminal
time reference. No bands or first-line timing could be established.
The [serial capture](tools/rmx1931/review/runs-20261224/capture-88da9df4b712/run1.log.gz)
is filed under 88da9df4b712 (fixed 14 s, no randomized arms). It ends at
t=88.87 s; this alone does not confirm the timed TWRP return or restore.

**Boot9: unverified.** No separate capture or film found. Sequence, image,
delay arm, visual result and return time are unknown. Do not count as a trial.

## Magisk restore baseline

2026-12-27: The owner installed Magisk and reflashed boot. Use the
[new local backup](../kernel-out/rmx1931_reference/crdroid-magisk-2026-12-27/)
for all future restores. Both files matched live TWRP partition SHA-256
reads before and after backup:

- boot.img: `1c86cd5d3b35482f11d41cf37c376a7abffdc50f91c8239e95b7b9168df17582`
- dtbo.img: `448037b45ba23a596062c14f3d1a6137097a594dcc7c44ccfc35c3a0681ce6cd`

Keep the December 24 unpatched boot only as a diagnostic build template.
Do not use the Boot8 restore ZIP: it would remove Magisk. Use only the
restore ZIP from the same magisk-1c86cd5d3b35 output directory and image
subfolder as the installed diagnostic. The installer checks DTBO but writes
only boot. Verify both hashes above in TWRP after restore, then confirm
Android startup and root. The new [display pair](../kernel-out/rmx1931-6.18-diagnostic/magisk-1c86cd5d3b35/e9801763e9f8/)
was checked offline only; no flash or reboot during backup.
