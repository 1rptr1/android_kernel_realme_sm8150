/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef RMX1931_FRAME_DIAG_H
#define RMX1931_FRAME_DIAG_H
struct drm_device;
struct seq_file;
#ifdef CONFIG_DEBUG_FS
void rmx1931_damage_show(struct seq_file *m);
void rmx1931_frame_event(unsigned int event, unsigned int id);
void rmx1931_frame_start(struct drm_device *dev, unsigned int after);
#else
static inline void rmx1931_frame_event(unsigned int event, unsigned int id) {}
static inline void rmx1931_frame_start(struct drm_device *dev, unsigned int after) {}
#endif
#endif
