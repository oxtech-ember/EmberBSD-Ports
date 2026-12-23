// SPDX-License-Identifier: GPL-2.0+
/*
 * ESP32-S31 PSRAM bring-up.
 *
 * Bring-up sequence: LDO → MPLL → MSPI controller → mode regs →
 * ID/density readout → timing tuning → PSRAM MMU.
 *
 * Copyright (C) 2026, Espressif Systems (Shanghai) CO LTD
 */

#include <cpu_func.h>
#include <log.h>
#include <stdio.h>
#include <asm/io.h>
#include <linux/bitops.h>
#include <linux/kernel.h>
#include <linux/types.h>

#include "spl_clk.h"
#include "spl_psram.h"
#include "spl_poll.h"

/*------------------------------------------------------------------------
 * LDO — PSRAM voltage domain
 *------------------------------------------------------------------------
 */
#define DR_REG_PMU_BASE                   0x20704000U
#define PMU_PSRAM_CFG_REG                 (DR_REG_PMU_BASE + 0x1E8)
#define PMU_PSRAM_XPD                     BIT(31)
#define PMU_EXT_LDO_CTRL_REG              (DR_REG_PMU_BASE + 0x218)
#define PMU_EXT_LDO_TIE_HIGH              BIT(0)
#define PMU_EXT_LDO_MUL_S                 3
#define PMU_EXT_LDO_MUL_M                 (0x7U << PMU_EXT_LDO_MUL_S)
#define PMU_EXT_LDO_DREF_S                6
#define PMU_EXT_LDO_DREF_M                (0xFU << PMU_EXT_LDO_DREF_S)

/*
 * PSRAM rail target is 1.8 V. The LDO output is
 * Vout = Vref(dref) * (4 + mul) / 4 with Vref(6) = 0.8 V, so dref=6,
 * mul=5 gives 0.8 * 9 / 4 = 1.800 V — an exact grid hit. Recompute
 * dref/mul from that formula if the target voltage ever changes.
 * TIE_HIGH (bypass regulation to the 3.3 V rail) stays cleared.
 */
#define PSRAM_LDO_DREF                    6
#define PSRAM_LDO_MUL                     5

static void psram_ldo_init(void)
{
	u32 v;

	v = readl((void *)PMU_EXT_LDO_CTRL_REG);
	v &= ~(PMU_EXT_LDO_TIE_HIGH | PMU_EXT_LDO_MUL_M | PMU_EXT_LDO_DREF_M);
	v |= PSRAM_LDO_MUL << PMU_EXT_LDO_MUL_S;
	v |= PSRAM_LDO_DREF << PMU_EXT_LDO_DREF_S;
	writel(v, (void *)PMU_EXT_LDO_CTRL_REG);

	setbits_le32((void *)PMU_PSRAM_CFG_REG, PMU_PSRAM_XPD);
}

/* The shared SPL clock setup enables MPLL before the PSRAM controller. */
#define DR_REG_HP_SYS_CLKRST_BASE         0x20587000U
#define PSRAM_MPLL_FREQ_MHZ               500

/*------------------------------------------------------------------------
 * MSPI controller clock
 *
 * Touches HP_SYS_CLKRST.psram_ctrl0 for module clock + reset + clock
 * source select. MSPI_ID_2 and _ID_3 alias the same register fields
 * here, so one write covers both.
 *------------------------------------------------------------------------
 */
#define HP_SYS_CLKRST_PSRAM_CTRL0_REG     (DR_REG_HP_SYS_CLKRST_BASE + 0x68)
#define PSRAM_SYS_CLK_EN                  BIT(0)
#define PSRAM_AXI_RST_EN                  BIT(1)
#define PSRAM_APB_RST_EN                  BIT(2)
#define PSRAM_CLK_SRC_SEL_S               5
#define PSRAM_CLK_SRC_SEL_M               (0x3U << PSRAM_CLK_SRC_SEL_S)
#define PSRAM_CLK_SRC_MPLL                BIT(PSRAM_CLK_SRC_SEL_S)
#define PSRAM_PLL_CLK_EN                  BIT(7)

static void psram_mspi_clock_init(void)
{
	setbits_le32((void *)HP_SYS_CLKRST_PSRAM_CTRL0_REG,
		     PSRAM_SYS_CLK_EN | PSRAM_PLL_CLK_EN);
	setbits_le32((void *)HP_SYS_CLKRST_PSRAM_CTRL0_REG,
		     PSRAM_AXI_RST_EN | PSRAM_APB_RST_EN);
	clrbits_le32((void *)HP_SYS_CLKRST_PSRAM_CTRL0_REG,
		     PSRAM_AXI_RST_EN | PSRAM_APB_RST_EN);
	clrsetbits_le32((void *)HP_SYS_CLKRST_PSRAM_CTRL0_REG,
			PSRAM_CLK_SRC_SEL_M, PSRAM_CLK_SRC_MPLL);
}

/*------------------------------------------------------------------------
 * MSPI pin drive + DQS enable
 *
 * The PSRAM data, CK and CS pins have the same layout, with the drive field
 * at bits [14:12]. DQS_0 is different: the drive field is at bits [17:15],
 * the pull-up is bit [13], and bit [0] enables the pin.
 *------------------------------------------------------------------------
 */
#define DR_REG_IOMUX_MSPI_PIN_BASE        0x20584000U
#define IOMUX_MSPI_PIN_DRV_S              12
#define IOMUX_MSPI_PIN_DRV_M              (0x7U << IOMUX_MSPI_PIN_DRV_S)
#define IOMUX_MSPI_PIN_PSRAM_DQS_0_XPD    BIT(0)
#define IOMUX_MSPI_PIN_PSRAM_DQS_0_WPU    BIT(13)
#define IOMUX_MSPI_PIN_PSRAM_DQS_0_DRV_S  15
#define IOMUX_MSPI_PIN_PSRAM_DQS_0_DRV_M  (0x7U << IOMUX_MSPI_PIN_PSRAM_DQS_0_DRV_S)
#define IOMUX_PSRAM_DQS_REG               (DR_REG_IOMUX_MSPI_PIN_BASE + 0x3C)
#define PSRAM_PIN_DRIVE_STRENGTH          2

static const u32 psram_pin_drv_regs[] = {
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x1C,  /* PSRAM_D */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x20,  /* PSRAM_Q */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x24,  /* PSRAM_WP */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x28,  /* PSRAM_HOLD */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x2C,  /* PSRAM_DQ4 */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x30,  /* PSRAM_DQ5 */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x34,  /* PSRAM_DQ6 */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x38,  /* PSRAM_DQ7 */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x40,  /* PSRAM_CK */
	DR_REG_IOMUX_MSPI_PIN_BASE + 0x44,  /* PSRAM_CS */
};

static void psram_pin_init(void)
{
	u32 drv = (u32)PSRAM_PIN_DRIVE_STRENGTH << IOMUX_MSPI_PIN_DRV_S;
	int i;

	for (i = 0; i < (int)ARRAY_SIZE(psram_pin_drv_regs); i++)
		clrsetbits_le32((void *)psram_pin_drv_regs[i],
				IOMUX_MSPI_PIN_DRV_M, drv);

	clrsetbits_le32((void *)IOMUX_PSRAM_DQS_REG,
			IOMUX_MSPI_PIN_PSRAM_DQS_0_DRV_M |
			IOMUX_MSPI_PIN_PSRAM_DQS_0_WPU,
			((u32)PSRAM_PIN_DRIVE_STRENGTH <<
			 IOMUX_MSPI_PIN_PSRAM_DQS_0_DRV_S) |
			IOMUX_MSPI_PIN_PSRAM_DQS_0_XPD);
}

/*------------------------------------------------------------------------
 * PSRAM controller — CS timing, page size, bus clock, DLL
 *------------------------------------------------------------------------
 */
#define DR_REG_PSRAM_MSPI0_BASE           0x20502000U

#define SPI_MEM_S_SRAM_CLK_REG            (DR_REG_PSRAM_MSPI0_BASE + 0x50)
#define SPI_MEM_S_SCLKCNT_L_S             0
#define SPI_MEM_S_SCLKCNT_H_S             8
#define SPI_MEM_S_SCLKCNT_N_S             16

#define SPI_SMEM_S_ECC_CTRL_REG           (DR_REG_PSRAM_MSPI0_BASE + 0x174)
#define SPI_SMEM_S_PAGE_SIZE_S            18
#define SPI_SMEM_S_PAGE_SIZE_M            (0x3U << SPI_SMEM_S_PAGE_SIZE_S)

#define SPI_SMEM_S_TIMING_CALI_REG        (DR_REG_PSRAM_MSPI0_BASE + 0x190)
#define SPI_SMEM_S_DLL_TIMING_CALI        BIT(5)

/* MSPI_ID_3 (used by ROM SPI helpers for mode-reg transactions) has its
 * own clock register on the MSPI1 block and its own DLL bit on the
 * MEM-path TIMING_CALI register. Both ID_2 and ID_3 must be configured
 * in lockstep or the ROM's cmd_start hangs forever.
 */
#define DR_REG_PSRAM_MSPI1_BASE           0x20503000U
#define SPI1_MEM_S_CLOCK_REG              (DR_REG_PSRAM_MSPI1_BASE + 0x14)
#define SPI_MEM_S_TIMING_CALI_REG         (DR_REG_PSRAM_MSPI0_BASE + 0x180)
#define SPI_MEM_S_DLL_TIMING_CALI         BIT(5)

#define SPI_SMEM_S_AC_REG                 (DR_REG_PSRAM_MSPI0_BASE + 0x1A0)
#define SPI_SMEM_S_CS_SETUP               BIT(0)
#define SPI_SMEM_S_CS_HOLD                BIT(1)
#define SPI_SMEM_S_CS_SETUP_TIME_S        2
#define SPI_SMEM_S_CS_SETUP_TIME_M        (0x1FU << SPI_SMEM_S_CS_SETUP_TIME_S)
#define SPI_SMEM_S_CS_HOLD_TIME_S         7
#define SPI_SMEM_S_CS_HOLD_TIME_M         (0x1FU << SPI_SMEM_S_CS_HOLD_TIME_S)
#define SPI_SMEM_S_CS_HOLD_DELAY_S        25
#define SPI_SMEM_S_CS_HOLD_DELAY_M        (0x3FU << SPI_SMEM_S_CS_HOLD_DELAY_S)
#define SPI_SMEM_S_SPLIT_TRANS_EN         BIT(31)

/* AP octal PSRAM defaults: setup=4, hold=4, hold_delay=3 cycles. */
#define AP_OCT_PSRAM_CS_SETUP_TIME        4
#define AP_OCT_PSRAM_CS_HOLD_TIME         4
#define AP_OCT_PSRAM_CS_HOLD_DELAY        3

/* PSRAM bus clock: MPLL (500 MHz) / divisor. The MPLL must stay at 500 MHz
 * for the EMAC's 125 MHz RGMII reference (CNNT_HP_EMAC_REF_CTRL.DIV = 3 ->
 * MPLL/4 = 125 MHz). The latencies below are those of ESP-IDF for 250 MHz,
 * thus they are also correct at the lower speeds.
 */
#define PSRAM_FAST_DIV                    2        /* 250 MHz, needs tuning */
#define PSRAM_SAFE_DIV                    4        /* 125 MHz, no tuning */
#define PSRAM_SLOW_DIV                    25       /* 20 MHz, to write test data */

/* Bus clock (clk_ll_set_bus_clock equivalent). freqdiv encoding:
 *   N = divisor - 1, L = N, H = divisor / 2 - 1. Both MSPI_ID_2
 *   (SMEM/AXI-cached path) and MSPI_ID_3 (MEM/command-mode path
 *   that the SPI transactions use) need their own clock.
 */
static void psram_set_bus_clock(u32 freqdiv)
{
	u32 freqbits = ((freqdiv - 1) << SPI_MEM_S_SCLKCNT_N_S) |
		       ((freqdiv / 2 - 1) << SPI_MEM_S_SCLKCNT_H_S) |
		       ((freqdiv - 1) << SPI_MEM_S_SCLKCNT_L_S);

	writel(freqbits, (void *)SPI1_MEM_S_CLOCK_REG);
	writel(freqbits, (void *)SPI_MEM_S_SRAM_CLK_REG);
}

static void psram_ctrlr_init(void)
{
	u32 ac;

	/* CS timing — written together with split-trans enable. */
	ac = SPI_SMEM_S_CS_SETUP | SPI_SMEM_S_CS_HOLD |
	     ((u32)(AP_OCT_PSRAM_CS_SETUP_TIME - 1) << SPI_SMEM_S_CS_SETUP_TIME_S) |
	     ((u32)(AP_OCT_PSRAM_CS_HOLD_TIME - 1) << SPI_SMEM_S_CS_HOLD_TIME_S) |
	     ((u32)(AP_OCT_PSRAM_CS_HOLD_DELAY - 1) << SPI_SMEM_S_CS_HOLD_DELAY_S) |
	     SPI_SMEM_S_SPLIT_TRANS_EN;
	writel(ac, (void *)SPI_SMEM_S_AC_REG);

	/* Page size = 2048 → field value 3 (AP octal PSRAM). */
	clrsetbits_le32((void *)SPI_SMEM_S_ECC_CTRL_REG, SPI_SMEM_S_PAGE_SIZE_M,
			3U << SPI_SMEM_S_PAGE_SIZE_S);

	psram_set_bus_clock(PSRAM_SAFE_DIV);

	/* DLL enable for timing calibration — both SMEM (PSRAM AXI) and
	 * MEM (ROM-helper command) paths.
	 */
	setbits_le32((void *)SPI_SMEM_S_TIMING_CALI_REG,
		     SPI_SMEM_S_DLL_TIMING_CALI);
	setbits_le32((void *)SPI_MEM_S_TIMING_CALI_REG,
		     SPI_MEM_S_DLL_TIMING_CALI);
}

/*------------------------------------------------------------------------
 * Mode register programming + ID readback (octal DTR SPI)
 *
 * Three ROM-exported helpers exist for this (S31 rom.ld):
 *   esp_rom_spi_set_op_mode = 0x2F800124
 *   esp_rom_spi_cmd_config  = 0x2F80011C
 *   esp_rom_spi_cmd_start   = 0x2F800120
 *------------------------------------------------------------------------
 */
/* MSPI1 controller register addresses for command-mode PSRAM access.
 * We re-implement the three ROM SPI helpers as direct register pokes
 * because the ROM versions at 0x2F80011C/120/124 hang for reasons we
 * couldn't pin down.
 */
#define SPI1_MEM_S_CMD_REG                (DR_REG_PSRAM_MSPI1_BASE + 0x00)
#define SPI1_MEM_S_ADDR_REG               (DR_REG_PSRAM_MSPI1_BASE + 0x04)
#define SPI1_MEM_S_CTRL_REG               (DR_REG_PSRAM_MSPI1_BASE + 0x08)
#define SPI1_MEM_S_USER_REG               (DR_REG_PSRAM_MSPI1_BASE + 0x18)
#define SPI1_MEM_S_USER1_REG              (DR_REG_PSRAM_MSPI1_BASE + 0x1C)
#define SPI1_MEM_S_USER2_REG              (DR_REG_PSRAM_MSPI1_BASE + 0x20)
#define SPI1_MEM_S_MOSI_DLEN_REG          (DR_REG_PSRAM_MSPI1_BASE + 0x24)
#define SPI1_MEM_S_MISO_DLEN_REG          (DR_REG_PSRAM_MSPI1_BASE + 0x28)
#define SPI1_MEM_S_MISC_REG               (DR_REG_PSRAM_MSPI1_BASE + 0x34)
#define SPI1_MEM_S_CACHE_FCTRL_REG        (DR_REG_PSRAM_MSPI1_BASE + 0x3C)
#define SPI1_MEM_S_W0_REG                 (DR_REG_PSRAM_MSPI1_BASE + 0x58)
#define SPI1_MEM_S_DDR_REG                (DR_REG_PSRAM_MSPI1_BASE + 0xD4)

#define S1_USR                            BIT(18)
#define S1_USR_MOSI                       BIT(27)
#define S1_USR_MISO                       BIT(28)
#define S1_USR_DUMMY                      BIT(29)
#define S1_USR_ADDR                       BIT(30)
#define S1_USR_COMMAND                    BIT(31)
#define S1_USR_DUMMY_CYCLELEN_M           (0x3FU << 0)
#define S1_USR_ADDR_BITLEN_S              26
#define S1_USR_ADDR_BITLEN_M              (0x3FU << S1_USR_ADDR_BITLEN_S)
#define S1_USR_COMMAND_VALUE_M            (0xFFFFU << 0)
#define S1_USR_COMMAND_BITLEN_S           28
#define S1_USR_COMMAND_BITLEN_M           (0xFU << S1_USR_COMMAND_BITLEN_S)
#define S1_USR_MOSI_DBITLEN_M             (0x3FFU << 0)
#define S1_USR_MISO_DBITLEN_M             (0x3FFU << 0)
#define S1_CS0_DIS                        BIT(0)
#define S1_CS1_DIS                        BIT(1)
#define S1_CACHE_USR_ADDR_4BYTE           BIT(1)

/* CTRL_REG mode bits (OPI DTR uses oct + fastrd). */
#define S1_FDOUT_OCT                      BIT(4)
#define S1_FDIN_OCT                       BIT(5)
#define S1_FADDR_OCT                      BIT(6)
#define S1_FCMD_QUAD                      BIT(8)
#define S1_FCMD_OCT                       BIT(9)
#define S1_FASTRD_MODE                    BIT(13)
#define S1_FREAD_DUAL                     BIT(14)
#define S1_FREAD_QUAD                     BIT(20)
#define S1_FREAD_DIO                      BIT(23)
#define S1_FREAD_QIO                      BIT(24)
#define S1_CTRL_MODE_CLEAR_M              (S1_FCMD_OCT | S1_FCMD_QUAD | \
					  S1_FREAD_QIO | S1_FREAD_QUAD | \
					  S1_FREAD_DIO | S1_FREAD_DUAL | \
					  S1_FASTRD_MODE | S1_FADDR_OCT | \
					  S1_FDIN_OCT | S1_FDOUT_OCT)

#define S1_FWRITE_DUAL                    BIT(12)
#define S1_FWRITE_QUAD                    BIT(13)
#define S1_FWRITE_DIO                     BIT(14)
#define S1_FWRITE_QIO                     BIT(15)
#define S1_USER_MODE_CLEAR_M              (S1_FWRITE_DUAL | S1_FWRITE_DIO | \
					  S1_FWRITE_QUAD | S1_FWRITE_QIO)

/* DDR_REG bits. */
#define S1_FMEM_DDR_EN                    BIT(0)
#define S1_FMEM_VAR_DUMMY                 BIT(1)
#define S1_FMEM_DDR_CMD_DIS               BIT(4)

#define AP_OCT_PSRAM_REG_READ             0x4040
#define AP_OCT_PSRAM_REG_WRITE            0xC0C0
#define AP_OCT_PSRAM_RD_REG_DUMMY_BITLEN  (2 * (9 - 1))

#define PSRAM_MSPI_ID                     3        /* PSRAM controller uses MSPI3 path */
#define PSRAM_CS_MASK                     BIT(1)

#define AP_OCT_PSRAM_RD_LATENCY           6
#define AP_OCT_PSRAM_WR_LATENCY           3

union psram_mr0 {
	struct {
		u8 drive_str   : 2;
		u8 read_latency: 3;
		u8 lt          : 1;
		u8 rsvd6       : 1;
		u8 tso         : 1;
	};
	u8 val;
};

union psram_mr2 {
	struct {
		u8 density : 3;
		u8 dev_id  : 2;
		u8 kgd     : 3;
	};
	u8 val;
};

union psram_mr4 {
	struct {
		u8 pasr       : 3;
		u8 rf         : 2;
		u8 wr_latency : 3;
	};
	u8 val;
};

union psram_mr8 {
	struct {
		u8 bl    : 2;
		u8 bt    : 1;
		u8 rbx   : 1;
		u8 rsvd5 : 2;
		u8 x16   : 1;
		u8 rsvd7 : 1;
	};
	u8 val;
};

/* Direct-register replacement for esp_rom_spi_set_op_mode(OPI_DTR_MODE)
 * on the MSPI1 controller — clears any prior mode bits, sets octal CMD
 * + ADDR + IN + OUT + FASTRD in CTRL, enables DDR + drives CMD in DDR
 * mode in DDR_REG.
 */
static void spi1_set_op_mode_opi_dtr(void)
{
	clrbits_le32((void *)SPI1_MEM_S_CTRL_REG, S1_CTRL_MODE_CLEAR_M);
	clrbits_le32((void *)SPI1_MEM_S_USER_REG, S1_USER_MODE_CLEAR_M);
	setbits_le32((void *)SPI1_MEM_S_CTRL_REG,
		     S1_FCMD_OCT | S1_FADDR_OCT | S1_FDIN_OCT |
			     S1_FDOUT_OCT | S1_FASTRD_MODE);
	clrbits_le32((void *)SPI1_MEM_S_DDR_REG, S1_FMEM_DDR_CMD_DIS);
	setbits_le32((void *)SPI1_MEM_S_DDR_REG, S1_FMEM_DDR_EN);
}

/* The data registers hold at most 64 bytes. */
#define PSRAM_XACT_MAX_BYTES              64

static int psram_xact(u16 cmd, u32 addr, const u32 *tx, u32 tx_bits,
		       u32 *rx, u32 rx_bits, u32 dummy)
{
	const u32 cmd_bit_len = 16;
	const u32 addr_bit_len = 32;
	u32 user, i;
	bool ready;

	/* Wait for prior transaction (if any). OPI-DTR mode is set once
	 * by the caller (psram_mode_reg_init) before the batch of
	 * transactions; the mode bits don't change between calls.
	 */
	if (!s31_poll_register((void *)SPI1_MEM_S_CMD_REG, ~0U, 0)) {
		puts("spl: PSRAM SPI idle timeout\n");
		return -1;
	}

	/* USER2: command value + bitlen (- 1). */
	writel(((u32)cmd & 0xFFFF) |
	       ((cmd_bit_len - 1) << S1_USR_COMMAND_BITLEN_S),
	       (void *)SPI1_MEM_S_USER2_REG);

	/* USER1: addr bitlen (- 1) and dummy cyclelen (- 1) if any. */
	{
		u32 user1 = (addr_bit_len - 1) << S1_USR_ADDR_BITLEN_S;

		if (dummy)
			user1 |= (dummy - 1) & S1_USR_DUMMY_CYCLELEN_M;
		writel(user1, (void *)SPI1_MEM_S_USER1_REG);
	}

	/* Address. 32-bit means 4-byte mode in CACHE_FCTRL. */
	writel(addr, (void *)SPI1_MEM_S_ADDR_REG);
	setbits_le32((void *)SPI1_MEM_S_CACHE_FCTRL_REG,
		     S1_CACHE_USR_ADDR_4BYTE);

	/* USER: enable phases for this command. */
	user = S1_USR_COMMAND | S1_USR_ADDR;
	if (dummy)
		user |= S1_USR_DUMMY;
	if (tx_bits) {
		user |= S1_USR_MOSI;
		writel((tx_bits - 1) & S1_USR_MOSI_DBITLEN_M,
		       (void *)SPI1_MEM_S_MOSI_DLEN_REG);
		for (i = 0; tx && i < DIV_ROUND_UP(tx_bits, 32); i++)
			writel(tx[i], (void *)(SPI1_MEM_S_W0_REG + i * 4));
	} else {
		writel(0, (void *)SPI1_MEM_S_MOSI_DLEN_REG);
	}
	if (rx_bits) {
		user |= S1_USR_MISO;
		writel((rx_bits - 1) & S1_USR_MISO_DBITLEN_M,
		       (void *)SPI1_MEM_S_MISO_DLEN_REG);
	} else {
		writel(0, (void *)SPI1_MEM_S_MISO_DLEN_REG);
	}
	writel(user, (void *)SPI1_MEM_S_USER_REG);

	/* CS select: PSRAM is on CS1. Disable CS0 (default), enable CS1. */
	setbits_le32((void *)SPI1_MEM_S_MISC_REG, S1_CS0_DIS);
	clrbits_le32((void *)SPI1_MEM_S_MISC_REG, S1_CS1_DIS);

	/* Trigger. */
	setbits_le32((void *)SPI1_MEM_S_CMD_REG, S1_USR);
	ready = s31_poll_register((void *)SPI1_MEM_S_CMD_REG, S1_USR, 0);

	/* Disable PSRAM first. Never select flash while a command is pending. */
	setbits_le32((void *)SPI1_MEM_S_MISC_REG, S1_CS1_DIS);
	if (!ready) {
		puts("spl: PSRAM SPI transfer timeout\n");
		return -1;
	}
	clrbits_le32((void *)SPI1_MEM_S_MISC_REG, S1_CS0_DIS);

	for (i = 0; rx && i < DIV_ROUND_UP(rx_bits, 32); i++)
		rx[i] = readl((void *)(SPI1_MEM_S_W0_REG + i * 4));
	return 0;
}

static u32 s_psram_size;

static int psram_mode_reg_init(void)
{
	u32 rx_buf = 0;
	u32 tx_buf;
	union psram_mr0 mr0;
	union psram_mr2 mr2;
	union psram_mr4 mr4;
	union psram_mr8 mr8;

	spi1_set_op_mode_opi_dtr();

	/* Read MR0 from addr 0 (the read returns MR0 + MR1; we only use
	 * MR0 here).
	 */
	debug("spl: PSRAM SPI transaction 1\n");
	if (psram_xact(AP_OCT_PSRAM_REG_READ, 0, NULL, 0, &rx_buf, 16,
		   AP_OCT_PSRAM_RD_REG_DUMMY_BITLEN))
		return -1;
	mr0.val = rx_buf & 0xFF;

	/* Read MR4 (addr 4 brings back MR4 + MR8). */
	debug("spl: PSRAM SPI transaction 2\n");
	if (psram_xact(AP_OCT_PSRAM_REG_READ, 4, NULL, 0, &rx_buf, 16,
		   AP_OCT_PSRAM_RD_REG_DUMMY_BITLEN))
		return -1;
	mr4.val = rx_buf & 0xFF;

	/* Update MR0 latency / drive, then write back. */
	mr0.lt = 1;
	mr0.read_latency = AP_OCT_PSRAM_RD_LATENCY;
	mr0.drive_str = 0;
	tx_buf = mr0.val;
	debug("spl: PSRAM SPI transaction 3\n");
	if (psram_xact(AP_OCT_PSRAM_REG_WRITE, 0, &tx_buf, 16, NULL, 0, 0))
		return -1;

	/* Update MR4 wr_latency, then write back. */
	mr4.wr_latency = AP_OCT_PSRAM_WR_LATENCY;
	tx_buf = mr4.val;
	debug("spl: PSRAM SPI transaction 4\n");
	if (psram_xact(AP_OCT_PSRAM_REG_WRITE, 4, &tx_buf, 16, NULL, 0, 0))
		return -1;

	/* Read MR8 (8 bits at addr 8). */
	debug("spl: PSRAM SPI transaction 5\n");
	if (psram_xact(AP_OCT_PSRAM_REG_READ, 8, NULL, 0, &rx_buf, 8,
		   AP_OCT_PSRAM_RD_REG_DUMMY_BITLEN))
		return -1;
	mr8.val = rx_buf & 0xFF;

	/* Update MR8 burst length, then write back. */
	mr8.bl = 3;    /* 2048-byte burst */
	mr8.bt = 0;    /* wrap */
	mr8.rbx = 1;
	mr8.x16 = 0;
	tx_buf = mr8.val;
	debug("spl: PSRAM SPI transaction 6\n");
	if (psram_xact(AP_OCT_PSRAM_REG_WRITE, 8, &tx_buf, 16, NULL, 0, 0))
		return -1;

	/* Read MR2 for density (addr 2 brings MR2 + MR3). */
	debug("spl: PSRAM SPI transaction 7\n");
	if (psram_xact(AP_OCT_PSRAM_REG_READ, 2, NULL, 0, &rx_buf, 16,
		   AP_OCT_PSRAM_RD_REG_DUMMY_BITLEN))
		return -1;
	mr2.val = rx_buf & 0xFF;

	switch (mr2.density) {
	case 0x1:
		s_psram_size = 4 * 1024 * 1024;
		break;
	case 0x3:
		s_psram_size = 8 * 1024 * 1024;
		break;
	case 0x5:
		s_psram_size = 16 * 1024 * 1024;
		break;
	case 0x7:
		s_psram_size = 32 * 1024 * 1024;
		break;
	case 0x6:
		s_psram_size = 64 * 1024 * 1024;
		break;
	default:
		s_psram_size = 0;
		break;
	}
	return 0;
}

/*------------------------------------------------------------------------
 * SMEM controller config for AXI/cached PSRAM access
 *
 * All bits land in SPIMEM2 at DR_REG_PSRAM_MSPI0_BASE = 0x20502000.
 *------------------------------------------------------------------------
 */
#define SPI_MEM_S_CTRL1_REG               (DR_REG_PSRAM_MSPI0_BASE + 0x0C)
#define SPI_MEM_S_AR_SPLICE_EN            BIT(25)
#define SPI_MEM_S_AW_SPLICE_EN            BIT(26)

#define SPI_MEM_S_CACHE_FCTRL_REG_SMEM    (DR_REG_PSRAM_MSPI0_BASE + 0x3C)
#define SPI_MEM_S_AXI_REQ_EN              BIT(0)
#define SPI_CLOSE_AXI_INF_EN              BIT(31)

#define SPI_MEM_S_CACHE_SCTRL_REG         (DR_REG_PSRAM_MSPI0_BASE + 0x40)
#define SPI_MEM_S_CACHE_USR_SADDR_4BYTE   BIT(0)
#define SPI_MEM_S_USR_WR_SRAM_DUMMY       BIT(3)
#define SPI_MEM_S_USR_RD_SRAM_DUMMY       BIT(4)
#define SPI_MEM_S_CACHE_SRAM_USR_RCMD     BIT(5)
#define SPI_MEM_S_SRAM_RDUMMY_CYCLELEN_S  6
#define SPI_MEM_S_SRAM_ADDR_BITLEN_S      14
#define SPI_MEM_S_CACHE_SRAM_USR_WCMD     BIT(20)
#define SPI_MEM_S_SRAM_OCT                BIT(21)
#define SPI_MEM_S_SRAM_WDUMMY_CYCLELEN_S  22

#define SPI_MEM_S_SRAM_CMD_REG            (DR_REG_PSRAM_MSPI0_BASE + 0x44)
#define SPI_MEM_S_SDIN_OCT                BIT(18)
#define SPI_MEM_S_SDOUT_OCT               BIT(19)
#define SPI_MEM_S_SADDR_OCT               BIT(20)
#define SPI_MEM_S_SCMD_OCT                BIT(21)
#define SPI_MEM_S_SDUMMY_WOUT             BIT(23)
#define SPI_MEM_S_SDIN_HEX                BIT(26)
#define SPI_MEM_S_SDOUT_HEX               BIT(27)

#define SPI_MEM_S_SRAM_DRD_CMD_REG        (DR_REG_PSRAM_MSPI0_BASE + 0x48)
#define SPI_MEM_S_SRAM_DWR_CMD_REG        (DR_REG_PSRAM_MSPI0_BASE + 0x4C)
#define SPI_MEM_S_CACHE_SRAM_CMD_BITLEN_S 28

#define SPI_SMEM_S_DDR_REG_AXI            (DR_REG_PSRAM_MSPI0_BASE + 0xD8)
#define SPI_SMEM_S_DDR_EN                 BIT(0)
#define SPI_SMEM_S_VAR_DUMMY              BIT(1)
#define SPI_SMEM_S_DDR_RDAT_SWP           BIT(2)
#define SPI_SMEM_S_DDR_WDAT_SWP           BIT(3)

/* AP octal PSRAM command opcodes + bit widths. */
#define AP_OCT_PSRAM_SYNC_WRITE           0x8080
#define AP_OCT_PSRAM_SYNC_READ            0x0000
#define AP_OCT_PSRAM_CMD_BITLEN           16
#define AP_OCT_PSRAM_ADDR_BITLEN          32
#define AP_OCT_PSRAM_RD_DUMMY_BITLEN      (2 * (18 - 1))   /* 34 */
#define AP_OCT_PSRAM_WR_DUMMY_BITLEN      (2 * (9 - 1))    /* 16 */

static void psram_axi_config(void)
{
	u32 sctrl;
	u32 cmd_reg;

	/* SRAM_DWR_CMD: write cmd value + bitlen. */
	writel((u32)AP_OCT_PSRAM_SYNC_WRITE |
	       ((AP_OCT_PSRAM_CMD_BITLEN - 1) << SPI_MEM_S_CACHE_SRAM_CMD_BITLEN_S),
	       (void *)SPI_MEM_S_SRAM_DWR_CMD_REG);

	/* SRAM_DRD_CMD: read cmd value + bitlen. */
	writel((u32)AP_OCT_PSRAM_SYNC_READ |
	       ((AP_OCT_PSRAM_CMD_BITLEN - 1) << SPI_MEM_S_CACHE_SRAM_CMD_BITLEN_S),
	       (void *)SPI_MEM_S_SRAM_DRD_CMD_REG);

	/* CACHE_SCTRL: combine 4-byte addr, RD/WR cmd enables, RD/WR
	 * dummy enables + cyclelens, addr bitlen, octal mode flag.
	 */
	sctrl = SPI_MEM_S_CACHE_USR_SADDR_4BYTE |
		SPI_MEM_S_USR_WR_SRAM_DUMMY |
		SPI_MEM_S_USR_RD_SRAM_DUMMY |
		SPI_MEM_S_CACHE_SRAM_USR_RCMD |
		SPI_MEM_S_CACHE_SRAM_USR_WCMD |
		SPI_MEM_S_SRAM_OCT |
		((u32)(AP_OCT_PSRAM_RD_DUMMY_BITLEN - 1)
		 << SPI_MEM_S_SRAM_RDUMMY_CYCLELEN_S) |
		((u32)(AP_OCT_PSRAM_ADDR_BITLEN - 1)
		 << SPI_MEM_S_SRAM_ADDR_BITLEN_S) |
		((u32)(AP_OCT_PSRAM_WR_DUMMY_BITLEN - 1)
		 << SPI_MEM_S_SRAM_WDUMMY_CYCLELEN_S);
	writel(sctrl, (void *)SPI_MEM_S_CACHE_SCTRL_REG);

	/* SRAM_CMD: octal CMD/ADDR/DOUT/DIN + WOUT dummy. Preserves
	 * default SDUMMY_RIN=1 via RMW. Clear HEX bits explicitly.
	 */
	cmd_reg = readl((void *)SPI_MEM_S_SRAM_CMD_REG);
	cmd_reg |= SPI_MEM_S_SCMD_OCT | SPI_MEM_S_SADDR_OCT |
		   SPI_MEM_S_SDOUT_OCT | SPI_MEM_S_SDIN_OCT |
		   SPI_MEM_S_SDUMMY_WOUT;
	cmd_reg &= ~(SPI_MEM_S_SDIN_HEX | SPI_MEM_S_SDOUT_HEX);
	writel(cmd_reg, (void *)SPI_MEM_S_SRAM_CMD_REG);

	/* SMEM DDR: enable DDR + variable dummy. Clear data swap. */
	writel(SPI_SMEM_S_DDR_EN | SPI_SMEM_S_VAR_DUMMY,
	       (void *)SPI_SMEM_S_DDR_REG_AXI);

	/* CACHE_FCTRL: enable AXI access, clear close-axi-inf default. */
	setbits_le32((void *)SPI_MEM_S_CACHE_FCTRL_REG_SMEM,
		     SPI_MEM_S_AXI_REQ_EN);
	clrbits_le32((void *)SPI_MEM_S_CACHE_FCTRL_REG_SMEM,
		     SPI_CLOSE_AXI_INF_EN);

	/* CTRL1: enable AXI read + write splice. */
	setbits_le32((void *)SPI_MEM_S_CTRL1_REG,
		     SPI_MEM_S_AR_SPLICE_EN | SPI_MEM_S_AW_SPLICE_EN);
}

/*------------------------------------------------------------------------
 * Timing tuning for 250 MHz
 *
 * Follows ESP-IDF v6.1 mspi_timing_tuning.c and mspi_timing_by_dqs.c for the
 * ESP32-S31: write test data at a low speed, then find the first DQS phase
 * and the middle of the longest range of delay lines that read it correctly.
 * Unlike ESP-IDF, a narrow range or a failed memory test selects 125 MHz.
 *------------------------------------------------------------------------
 */
#define IOMUX_PSRAM_DQS_PHASE_S           1
#define IOMUX_PSRAM_DQS_PHASE_M           (0x3U << IOMUX_PSRAM_DQS_PHASE_S)
#define IOMUX_PSRAM_DQS_DELAY_90_S        7
#define IOMUX_PSRAM_DQS_DELAY_270_S       18
#define IOMUX_PSRAM_DQS_DELAY_M           ((0xFU << IOMUX_PSRAM_DQS_DELAY_90_S) | \
					   (0xFU << IOMUX_PSRAM_DQS_DELAY_270_S))
#define IOMUX_PSRAM_PIN_DLC_S             4
#define IOMUX_PSRAM_PIN_DLC_M             (0xFU << IOMUX_PSRAM_PIN_DLC_S)

#define PSRAM_TUNE_ADDR                   0x80
#define PSRAM_TUNE_WORDS                  32
#define PSRAM_TUNE_READS                  32
#define PSRAM_PHASES                      4
/* Points 0 to 14 delay DQS by 15 to 1; points 16 to 30 delay the data. */
#define PSRAM_DELAYS                      31
#define PSRAM_DELAY_NONE                  15
/* Smallest usable range: two good points on each side of the middle. */
#define PSRAM_MIN_DELAYS                  5

static const u32 psram_tune_data[PSRAM_TUNE_WORDS] = {
	0x7f786655, 0xa5ff005a, 0x3f3c33aa, 0xa5ff5a00,
	0x1f1e9955, 0xa5005aff, 0x0f0fccaa, 0xa55a00ff,
	0x07876655, 0xffa55a00, 0x03c333aa, 0xff00a55a,
	0x01e19955, 0xff005aa5, 0x00f0ccaa, 0xff5a00a5,
	0x80786655, 0x00a5ff5a, 0xc03c33aa, 0x00a55aff,
	0xe01e9355, 0x00ff5aa5, 0xf00fccaa, 0x005affa5,
	0xf8876655, 0x5aa5ff00, 0xfcc333aa, 0x5affa500,
	0xfee19955, 0x5a00a5ff, 0x11f0ccaa, 0x5a00ffa5,
};

static void psram_set_phase(u32 phase)
{
	clrsetbits_le32((void *)IOMUX_PSRAM_DQS_REG, IOMUX_PSRAM_DQS_PHASE_M,
			phase << IOMUX_PSRAM_DQS_PHASE_S);
}

static void psram_set_delay(u32 point)
{
	u32 dqs = point < PSRAM_DELAY_NONE ? PSRAM_DELAY_NONE - point : 0;
	u32 data = point > PSRAM_DELAY_NONE ? point - PSRAM_DELAY_NONE : 0;
	int i;

	clrsetbits_le32((void *)IOMUX_PSRAM_DQS_REG, IOMUX_PSRAM_DQS_DELAY_M,
			(dqs << IOMUX_PSRAM_DQS_DELAY_90_S) |
			(dqs << IOMUX_PSRAM_DQS_DELAY_270_S));
	for (i = 0; i < (int)ARRAY_SIZE(psram_pin_drv_regs); i++)
		clrsetbits_le32((void *)psram_pin_drv_regs[i],
				IOMUX_PSRAM_PIN_DLC_M,
				data << IOMUX_PSRAM_PIN_DLC_S);
}

/* Return 1 if the test data reads correctly, 0 if not, -1 on a timeout. */
static int psram_tune_check(void)
{
	const u32 words = PSRAM_XACT_MAX_BYTES / 4;
	u32 data[PSRAM_XACT_MAX_BYTES / 4];
	u32 i, j;

	for (i = 0; i < PSRAM_TUNE_WORDS; i += words) {
		if (psram_xact(AP_OCT_PSRAM_SYNC_READ, PSRAM_TUNE_ADDR + i * 4,
			       NULL, 0, data, PSRAM_XACT_MAX_BYTES * 8,
			       AP_OCT_PSRAM_RD_DUMMY_BITLEN))
			return -1;
		for (j = 0; j < words; j++)
			if (data[j] != psram_tune_data[i + j])
				return 0;
	}
	return 1;
}

/* Find the longest range of good points; return its length and last point. */
static u32 psram_longest_range(u32 good, u32 points, u32 *last)
{
	u32 i, length = 0, best = 0;

	*last = 0;
	for (i = 0; i < points; i++) {
		length = (good & BIT(i)) ? length + 1 : 0;
		if (length > best) {
			best = length;
			*last = i;
		}
	}
	return best;
}

/* Return 0 with the 250 MHz settings in place, or -1 if none is safe. */
static int psram_tune(void)
{
	const u32 words = PSRAM_XACT_MAX_BYTES / 4;
	u32 good, i, n, last, length, phase;
	int ok;

	/* The controller waits a fixed time during the tuning. */
	clrbits_le32((void *)SPI1_MEM_S_DDR_REG, S1_FMEM_VAR_DUMMY);
	psram_set_bus_clock(PSRAM_SLOW_DIV);
	for (i = 0; i < PSRAM_TUNE_WORDS; i += words)
		if (psram_xact(AP_OCT_PSRAM_SYNC_WRITE, PSRAM_TUNE_ADDR + i * 4,
			       &psram_tune_data[i], PSRAM_XACT_MAX_BYTES * 8,
			       NULL, 0, AP_OCT_PSRAM_WR_DUMMY_BITLEN))
			return -1;
	if (psram_tune_check() != 1) {
		puts("spl: PSRAM test data write failed\n");
		return -1;
	}

	psram_set_bus_clock(PSRAM_FAST_DIV);
	for (good = 0, i = 0; i < PSRAM_PHASES; i++) {
		psram_set_phase(i);
		ok = psram_tune_check();
		if (ok < 0)
			return -1;
		if (ok)
			good |= BIT(i);
	}
	length = psram_longest_range(good, PSRAM_PHASES, &last);
	phase = length ? last - length + 1 : 0;
	psram_set_phase(phase);

	for (good = 0, i = 0; i < PSRAM_DELAYS; i++) {
		psram_set_delay(i);
		for (ok = 1, n = 0; ok == 1 && n < PSRAM_TUNE_READS; n++)
			ok = psram_tune_check();
		if (ok < 0)
			return -1;
		if (ok)
			good |= BIT(i);
	}
	length = psram_longest_range(good, PSRAM_DELAYS, &last);
	printf("spl: PSRAM 250 MHz phase %u, delays %08x\n", phase, good);
	if (length < PSRAM_MIN_DELAYS)
		return -1;
	psram_set_delay(last - length / 2);
	return psram_tune_check() == 1 ? 0 : -1;
}

static void psram_set_safe_speed(void)
{
	psram_set_bus_clock(PSRAM_SAFE_DIV);
	psram_set_phase(0);
	psram_set_delay(PSRAM_DELAY_NONE);
	puts("spl: PSRAM uses 125 MHz\n");
}

/*------------------------------------------------------------------------
 * PSRAM MMU map
 *
 * Uses the same SPIMEM2 MMU as OpenSBI's flash MMU but with MMU ID 1
 * (PSRAM) instead of ID 0 (flash). 64 KB pages. Same INDEX/CONTENT
 * register pair, different VALID/ACCESS bit positions:
 *   PSRAM:  bits[9:0] paddr_page | BIT(10) ACCESS_PSRAM | BIT(11) VALID
 *   (Flash: bits[9:0] paddr_page | 0      ACCESS_FLASH | BIT(12) VALID)
 *
 * After writing the entries, invalidate the L1 I-cache for the PSRAM
 * range so any speculative prefetch / autoload that captured stale
 * PSRAM contents pre-MMU is dropped.
 *------------------------------------------------------------------------
 */
#define SPI_MEM_S_MMU_ITEM_CONTENT_REG    (DR_REG_PSRAM_MSPI0_BASE + 0x37C)
#define SPI_MEM_S_MMU_ITEM_INDEX_REG      (DR_REG_PSRAM_MSPI0_BASE + 0x380)
#define SOC_MMU_PSRAM_VALID               BIT(11)
#define SOC_MMU_ACCESS_PSRAM              BIT(10)
#define S31_MMU_PAGE_SIZE                 0x10000U     /* 64 KB */

static void psram_mmu_map(u32 psram_size_bytes)
{
	u32 page_count = psram_size_bytes / S31_MMU_PAGE_SIZE;
	u32 i;

	/* MMU has 1024 entries × 64 KB = 64 MB max. Clamp in case a
	 * larger density code ever appears.
	 */
	if (page_count > 1024)
		page_count = 1024;

	for (i = 0; i < page_count; i++) {
		writel(i, (void *)SPI_MEM_S_MMU_ITEM_INDEX_REG);
		writel(i | SOC_MMU_PSRAM_VALID | SOC_MMU_ACCESS_PSRAM,
		       (void *)SPI_MEM_S_MMU_ITEM_CONTENT_REG);
	}

	/* Drop any I-cache lines that captured stale PSRAM contents (via
	 * speculative prefetch / autoload) before this MMU programming.
	 */
	invalidate_icache_range(PSRAM_VADDR_START,
				PSRAM_VADDR_START +
				page_count * S31_MMU_PAGE_SIZE);
}

/*
 * Write and read more data than the cache holds, so that the test also uses
 * the write timing of the memory controller. The memory is still empty.
 */
#define PSRAM_TEST_WORDS                  (256U * 1024 / 4)

static int psram_memory_test(volatile u32 *mem)
{
	u32 pass, i;

	for (pass = 0; pass < 2; pass++) {
		const u32 invert = pass ? ~0U : 0;

		for (i = 0; i < PSRAM_TEST_WORDS; i++)
			mem[i] = (i * 0x9e3779b1U) ^ invert;
		for (i = 0; i < PSRAM_TEST_WORDS; i++)
			if (mem[i] != ((i * 0x9e3779b1U) ^ invert))
				return -1;
	}
	return 0;
}

/*------------------------------------------------------------------------
 * Data cache autoload
 *
 * After a miss in the section, the L1 data cache also reads the lines that
 * follow. This makes sequential access to the PSRAM faster. OpenSBI keeps the
 * state when it stops the cache for a flash operation. Do not use autoload in
 * the instruction caches: it makes page faults and short programs slower.
 *------------------------------------------------------------------------
 */
#define DR_REG_CACHE_BASE                 0x2C000000U
#define CACHE_L1_DCACHE_AUTOLOAD_CTRL_REG (DR_REG_CACHE_BASE + 0x138)
#define CACHE_AUTOLOAD_ENA                BIT(0)   /* ascending, on a miss */
#define CACHE_AUTOLOAD_SCT0_ENA           BIT(8)
#define CACHE_L1_DCACHE_AUTOLOAD_SCT0_ADDR_REG (DR_REG_CACHE_BASE + 0x13C)
#define CACHE_L1_DCACHE_AUTOLOAD_SCT0_SIZE_REG (DR_REG_CACHE_BASE + 0x140)

static void psram_autoload_enable(u32 psram_size_bytes)
{
	writel(0, (void *)CACHE_L1_DCACHE_AUTOLOAD_CTRL_REG);
	writel(PSRAM_VADDR_START, (void *)CACHE_L1_DCACHE_AUTOLOAD_SCT0_ADDR_REG);
	writel(psram_size_bytes, (void *)CACHE_L1_DCACHE_AUTOLOAD_SCT0_SIZE_REG);
	writel(CACHE_AUTOLOAD_ENA | CACHE_AUTOLOAD_SCT0_ENA,
	       (void *)CACHE_L1_DCACHE_AUTOLOAD_CTRL_REG);
}

int psram_init(void)
{
	bool fast;

	debug("spl: PSRAM LDO begin\n");
	psram_ldo_init();
	debug("spl: MPLL init begin\n");
	if (s31_spl_mpll_enable()) {
		puts("spl: MPLL init failed\n");
		return -1;
	}
	debug("spl: MPLL init done\n");
	debug("spl: PSRAM clock begin\n");
	psram_mspi_clock_init();
	debug("spl: PSRAM pins begin\n");
	psram_pin_init();
	/* A warm reset can keep the settings of an earlier tuning. */
	psram_set_phase(0);
	psram_set_delay(PSRAM_DELAY_NONE);
	debug("spl: PSRAM controller begin\n");
	psram_ctrlr_init();
	debug("spl: PSRAM mode registers begin\n");
	if (psram_mode_reg_init())
		return -1;
	if (!s_psram_size)
		return -1;
	debug("spl: PSRAM tuning begin\n");
	fast = psram_tune() == 0;
	if (!fast)
		psram_set_safe_speed();
	debug("spl: PSRAM AXI begin\n");
	psram_axi_config();
	printf("ESP32-S31 PSRAM density: %u MiB\n", s_psram_size / (1024U * 1024U));
	debug("spl: PSRAM MMU begin\n");
	psram_mmu_map(s_psram_size);
	debug("spl: PSRAM MMU done\n");
	if (psram_memory_test((volatile u32 *)PSRAM_VADDR_START)) {
		puts("spl: PSRAM test failed\n");
		if (!fast)
			return -1;
		/* Do not change the clock while the cache writes back. */
		flush_dcache_range(PSRAM_VADDR_START, PSRAM_VADDR_START +
				   PSRAM_TEST_WORDS * 4);
		psram_set_safe_speed();
		if (psram_memory_test((volatile u32 *)PSRAM_VADDR_START))
			return -1;
	}
	psram_autoload_enable(s_psram_size);
	return 0;
}

u32 psram_size_bytes(void)
{
	return s_psram_size;
}
