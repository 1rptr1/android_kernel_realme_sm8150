// SPDX-License-Identifier: GPL-2.0-only
/*
 * The stock bootloader needs the downstream base DTB for its overlay
 * fixups. Keep that handoff intact until its RAM map and /chosen are final.
 * Only the early, writable FDT mapping is used here, before the OF scan.
 */
#include <linux/cache.h>
#include <linux/init.h>
#include <linux/libfdt.h>
#include <linux/printk.h>
#include <linux/sizes.h>
#include <asm/setup.h>

#ifdef CONFIG_DRM_PANEL_SAMSUNG_SOFEF03F_M
extern const u8 __dtb_rmx1931_display_begin[];
#define SAMURAI_FDT __dtb_rmx1931_display_begin
#else
extern const u8 __dtb_rmx1931_board_begin[];
#define SAMURAI_FDT __dtb_rmx1931_board_begin
#endif
static u8 board[SZ_256K] __initdata __aligned(8);

static bool __init matches_samurai(const void *src)
{
	const fdt32_t *id;
	int len;

	if (fdt_check_header(src) || fdt_node_check_compatible(src, 0, "qcom,sm8150"))
		return false;
	id = fdt_getprop(src, 0, "oppo,dtsi_no", &len);
	if (!id || len != 4 || fdt32_ld(id) != 19781)
		return false;
	id = fdt_getprop(src, 0, "qcom,msm-id", &len);
	return id && len == 8 && fdt32_ld(id) == 339 &&
	       fdt32_ld(id + 1) == 0x20000 &&
	       fdt_path_offset(src, "/soc/ufshc@1d84000") >= 0 &&
	       fdt_path_offset(src, "/reserved-memory/pil_buffer_p2_region@a0000000")
		       == -FDT_ERR_NOTFOUND;
}

/* Require every fixed vendor carveout to be covered, including ranges
 * split into adjacent nodes such as XBL/AOP and its command database.
 */
static bool __init covered(int parent, u64 start, u64 size, bool nomap)
{
	u64 end = start + size;

	if (end <= start)
		return false;
	while (start < end) {
		u64 next = start;
		int node;

		fdt_for_each_subnode(node, board, parent) {
			const fdt64_t *reg;
			u64 base, limit;
			int len;

			reg = fdt_getprop(board, node, "reg", &len);
			if (!reg || len != 16)
				continue;
			if (nomap && !fdt_getprop(board, node, "no-map", NULL))
				continue;
			base = fdt64_ld(reg);
			limit = base + fdt64_ld(reg + 1);
			if (base <= start && limit > next)
				next = limit;
		}
		if (next == start)
			return false;
		start = next;
	}
	return true;
}

static int __init preserve_reservations(const void *src)
{
	int from = fdt_path_offset(src, "/reserved-memory");
	int to = fdt_path_offset(board, "/reserved-memory");
	int count, i, node;

	if (from < 0 || to < 0 || fdt_address_cells(src, from) != 2 ||
	    fdt_size_cells(src, from) != 2)
		return -FDT_ERR_BADLAYOUT;
	fdt_for_each_subnode(node, src, from) {
		const fdt64_t *reg;
		int len;

		reg = fdt_getprop(src, node, "reg", &len);
		if (!reg && len == -FDT_ERR_NOTFOUND)
			continue; /* Dynamically allocated vendor pools. */
		if (!reg || len <= 0 || len % 16)
			return -FDT_ERR_BADVALUE;
		for (i = 0; i < len / 8; i += 2) {
			if (!covered(to, fdt64_ld(reg + i), fdt64_ld(reg + i + 1),
				     fdt_getprop(src, node, "no-map", NULL) != NULL))
				return -FDT_ERR_BADLAYOUT;
		}
	}
	if (node != -FDT_ERR_NOTFOUND)
		return node;
	count = fdt_num_mem_rsv(src);
	if (count < 0)
		return count;
	for (i = 0; i < count; i++) {
		u64 addr, size;
		int err = fdt_get_mem_rsv(src, i, &addr, &size);

		if (err)
			return err;
		err = fdt_add_mem_rsv(board, addr, size);
		if (err)
			return err;
	}
	return 0;
}

static int __init import_boot_data(const void *src)
{
	int from = fdt_path_offset(src, "/chosen");
	int to = fdt_path_offset(board, "/chosen");
	int node, prop, err, len;
	bool found = false;

	if (from < 0 || to < 0 || fdt_address_cells(src, 0) != 2 ||
	    fdt_size_cells(src, 0) != 2)
		return -FDT_ERR_BADLAYOUT;

	/* Preserve bootargs, initrd bounds, bootloader seeds and boot metadata.
	 * References to vendor devices must not become native phandles.
	 */
	fdt_for_each_property_offset(prop, src, from) {
		const char *name;
		const void *data = fdt_getprop_by_offset(src, prop, &name, &len);

		if (!data)
			return len;
		if (!strcmp(name, "phandle") || !strcmp(name, "linux,phandle") ||
		    !strcmp(name, "stdout-path") || !strcmp(name, "linux,stdout-path") ||
		    !strcmp(name, "interrupt-parent"))
			continue;
		err = fdt_setprop(board, to, name, data, len);
		if (err)
			return err;
	}
	if (prop != -FDT_ERR_NOTFOUND)
		return prop;

	to = fdt_path_offset(board, "/memory@80000000");
	if (to < 0)
		return to;
	fdt_for_each_subnode(node, src, 0) {
		const fdt64_t *reg;
		int i;

		if (fdt_stringlist_search(src, node, "device_type", "memory") < 0)
			continue;
		reg = fdt_getprop(src, node, "linux,usable-memory", &len);
		if (!reg)
			reg = fdt_getprop(src, node, "reg", &len);
		if (!reg || len <= 0 || len % 16)
			return -FDT_ERR_BADVALUE;
		for (i = 0; i < len / 8; i += 2) {
			if (!fdt64_ld(reg + i + 1))
				continue;
			if (!found)
				err = fdt_setprop(board, to, "reg", reg + i, 16);
			else
				err = fdt_appendprop(board, to, "reg", reg + i, 16);
			if (err)
				return err;
			found = true;
		}
	}
	if (node != -FDT_ERR_NOTFOUND)
		return node;
	return found ? 0 : -FDT_ERR_BADVALUE;
}

void __init rmx1931_fixup_fdt(void *fdt, int size)
{
	int err;

	if (size < (int)sizeof(struct fdt_header) || !matches_samurai(fdt))
		return;

	/* Keep the original physical address and lifetime. Only replace the
	 * handoff once the whole native tree fits in the mapped vendor blob.
	 */
	err = fdt_open_into(SAMURAI_FDT, board, sizeof(board));
	if (!err)
		err = preserve_reservations(fdt);
	if (!err)
		err = import_boot_data(fdt);
	if (!err)
		err = fdt_pack(board);
	if (!err)
		err = fdt_move(board, fdt, size);
	if (err)
		pr_err("RMX1931: keeping vendor FDT (libfdt error %d)\n", err);
	else
		pr_info("RMX1931: using native SM8150 board FDT\n");
	memzero_explicit(board, sizeof(board));
}
