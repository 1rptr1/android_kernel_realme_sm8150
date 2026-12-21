/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _ARM_SMMU_RMX1931_DIAG_H
#define _ARM_SMMU_RMX1931_DIAG_H

#include <linux/errno.h>
#include <linux/types.h>

struct iommu_domain;

struct arm_smmu_rmx1931_route {
	u32 sid, matches, index, smr, s2cr;
};

/* Temporary board diagnostic, not a mapping/control interface. */
struct arm_smmu_rmx1931_snapshot {
	u64 events, unhandled, printed, suppressed;
	u64 first_ns, last_ns, first_iova, last_iova;
	u64 dma_page_events, splash_events;
	u32 first_sid, last_sid;
	u32 cb, fsr, fsynr, live_sid;
	u64 far;
	phys_addr_t software_phys;
	bool table_ready, live_valid, bypass_disabled;
	bool routes_supported, atos_requested, atos_supported, atos_attempted;
	bool pm_enabled;
	u32 power_access, smmu_features, domain_stage;
	int atos_ret;
	u64 atos_begin_ns, atos_end_ns, atos_par, atos_phys;
	struct arm_smmu_rmx1931_route routes[2];
};

#if IS_REACHABLE(CONFIG_ARM_SMMU)
int arm_smmu_rmx1931_snapshot(struct iommu_domain *domain, dma_addr_t iova, bool hardware,
			    struct arm_smmu_rmx1931_snapshot *snapshot);
#else
static inline int arm_smmu_rmx1931_snapshot(struct iommu_domain *domain,
		dma_addr_t iova, bool hardware, struct arm_smmu_rmx1931_snapshot *snapshot)
{
	return -EOPNOTSUPP;
}
#endif
#endif
