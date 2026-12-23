// SPDX-License-Identifier: GPL-2.0+
/*
 * ESP32-S31 SPL cache/flash-MMU bring-up. Ported from the OpenSBI port's
 * cache_mmu.c so the SPL can map flash into the XIP window (0x40000000)
 * and read the FIT (OpenSBI + dtb) from it. Register/ROM addresses are
 * chip constants.
 */

#include <log.h>
#include <stdio.h>
#include <linux/kconfig.h>
#include <asm/io.h>
#include <linux/types.h>
#include <asm/arch-esp32s31/rom.h>

#include "spl_cache_mmu.h"

#define DR_REG_FLASH_SPI0_BASE         0x20500000U
#define DR_REG_PSRAM_MSPI0_BASE        0x20502000U
#define DR_REG_HP_SYS_CLKRST_BASE      0x20587000U

#define SPI_MEM_C_CACHE_FCTRL_REG      (DR_REG_FLASH_SPI0_BASE + 0x3CU)
#define SPI_MEM_C_AXI_REQ_EN           BIT(0)
#define SPI_CLOSE_AXI_INF_EN           BIT(31)

#define SPI_MEM_C_MMU_ITEM_CONTENT_REG (DR_REG_FLASH_SPI0_BASE + 0x37CU)
#define SPI_MEM_C_MMU_ITEM_INDEX_REG   (DR_REG_FLASH_SPI0_BASE + 0x380U)
#define SPI_MEM_C_MMU_POWER_CTRL_REG   (DR_REG_FLASH_SPI0_BASE + 0x384U)
#define SPI_MEM_S_MMU_POWER_CTRL_REG   (DR_REG_PSRAM_MSPI0_BASE + 0x384U)

#define SPI_MMU_PAGE_SIZE_M            (0x3U << 3)
#define SPI_MMU_PAGE_SIZE_FLASH_64K    (2U << 3)
#define SPI_MMU_PAGE_SIZE_PSRAM_64K    (0U << 3)

#define SOC_MMU_FLASH_INVALID          0U

#define HP_SYS_CLKRST_CACHE_CTRL0_REG  (DR_REG_HP_SYS_CLKRST_BASE + 0x38U)
#define CACHE_CTRL0_FORCE_ON_MASK      ((1U << 1) | (1U << 4) | (1U << 7) | (1U << 10))

#define S31_MMU_ENTRY_NUM              1024U
#define S31_NOR_PAGES                  (0x1000000U / 0x10000U)

static void reg_set_bits(u32 reg, u32 mask)
{
	writel(readl((void *)reg) | mask, (void *)reg);
}

static void reg_write_field(u32 reg, u32 mask, u32 val)
{
	writel((readl((void *)reg) & ~mask) | (val & mask), (void *)reg);
}

void cache_disable_all(void)
{
	debug("spl: cache disable I0\n");
	Cache_Disable_L1_CORE0_ICache();
	debug("spl: cache disable I1\n");
	Cache_Disable_L1_CORE1_ICache();
	debug("spl: cache disable D\n");
	Cache_Disable_L1_DCache();
	debug("spl: cache invalidate\n");
	Cache_Invalidate_All(CACHE_MAP_L1_ALL);
	debug("spl: cache disabled\n");
}

void cache_enable_all(void)
{
	debug("spl: cache enable D\n");
	Cache_Enable_L1_DCache(0);
	debug("spl: cache enable I0\n");
	Cache_Enable_L1_CORE0_ICache(0);
	debug("spl: cache enable I1\n");
	Cache_Enable_L1_CORE1_ICache(0);
	debug("spl: cache enabled\n");
}

void mmu_write_flash_entry(u32 entry_id, u32 content)
{
	writel(entry_id, (void *)SPI_MEM_C_MMU_ITEM_INDEX_REG);
	writel(content, (void *)SPI_MEM_C_MMU_ITEM_CONTENT_REG);
}

void s31_spl_cache_mmu_init(void)
{
	u32 i;

	reg_set_bits(HP_SYS_CLKRST_CACHE_CTRL0_REG, CACHE_CTRL0_FORCE_ON_MASK);
	cache_disable_all();
	reg_write_field(SPI_MEM_C_MMU_POWER_CTRL_REG, SPI_MMU_PAGE_SIZE_M,
			SPI_MMU_PAGE_SIZE_FLASH_64K);
	reg_write_field(SPI_MEM_S_MMU_POWER_CTRL_REG, SPI_MMU_PAGE_SIZE_M,
			SPI_MMU_PAGE_SIZE_PSRAM_64K);
	debug("spl: cache invalidate flash mappings\n");
	for (i = 0; i < S31_MMU_ENTRY_NUM; i++) {
		u32 entry = SOC_MMU_FLASH_INVALID;

		/* Flash uses its own C-MMU; PSRAM uses the separate S-MMU. */
		if (IS_ENABLED(CONFIG_ESP32S31_NOR_MAP) && i < S31_NOR_PAGES)
			entry = SOC_MMU_FLASH_VALID | SOC_MMU_ACCESS_FLASH | i;
		mmu_write_flash_entry(i, entry);
	}
	if (IS_ENABLED(CONFIG_ESP32S31_NOR_MAP)) {
		/* Open the flash AXI path while the external caches are off. */
		reg_write_field(SPI_MEM_C_CACHE_FCTRL_REG,
				SPI_MEM_C_AXI_REQ_EN | SPI_CLOSE_AXI_INF_EN,
				SPI_MEM_C_AXI_REQ_EN);
	}
	cache_enable_all();
}

/*
 * Override the ROM PMA so M-mode can write PSRAM. The ROM marks
 * 0x40000000-0x60000000 as R+X only (entry 15); add higher-priority
 * entry 7 (NAPOT, RWX) over the 64 MB PSRAM window, mirroring OpenSBI's
 * s31_pma_init. Without it, stores into PSRAM (e.g. the FIT load) trap.
 */
void s31_spl_pma_psram_rwx(void)
{
	/* NAPOT addr for base 0x50000000, size 0x04000000. */
	unsigned long addr = ((0x50000000UL | ((0x04000000UL >> 1) - 1)) >> 2);
	/* A=NAPOT(0xC<<28) | R(1<<4) | W(1<<3) | X(1<<2) | EN(1<<0). */
	unsigned long cfg = 0xC000001DUL;

	asm volatile ("csrw 0xbd7, %0" :: "r"(addr));
	asm volatile ("csrw 0xbc7, %0" :: "r"(cfg));
}
