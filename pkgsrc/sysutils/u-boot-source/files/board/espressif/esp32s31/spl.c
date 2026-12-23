// SPDX-License-Identifier: GPL-2.0+
/*
 * ESP32-S31 U-Boot SPL: the mask ROM's second-stage. Does first-stage SoC
 * bring-up (WDT, cache/MMU, PSRAM and clock tree), then receives a FIT
 * containing OpenSBI, U-Boot proper and a control DTB over UART.
 *
 * Copyright (C) 2026, Espressif Systems (Shanghai) CO LTD
 */

#include <spl.h>
#include <hang.h>
#include <log.h>
#include <stdio.h>
#include <string.h>
#include <u-boot/crc.h>
#include <asm/io.h>
#include <asm/arch-esp32s31/rom.h>
#include <linux/libfdt.h>
#include <asm/sections.h>
#include <linux/bitops.h>
#include <linux/kernel.h>

#include "spl_cache_mmu.h"
#include "spl_clk.h"
#include "spl_psram.h"
#include "spl_poll.h"
#include "psram-layout.h"
#if IS_ENABLED(CONFIG_ESP32S31_MOSAICO_BOOT_DISPLAY)
#include "mosaico_splash_core.h"
#endif

#if IS_ENABLED(CONFIG_ESP32S31_NOR_MAP)
/* SPI1 flash registers from the ESP32-S31 spi1_mem_c_reg.h contract. */
#define S31_FLASH_SPI1_BASE 0x20501000U
#define S31_FLASH_CMD      0x00
#define S31_FLASH_CTRL     0x08
#define S31_FLASH_USER     0x18
#define S31_FLASH_USER1    0x1c
#define S31_FLASH_USER2    0x20
#define S31_FLASH_MISO_LEN 0x28
#define S31_FLASH_W0       0x58
#define S31_FLASH_USR      BIT(18)
#define S31_FLASH_WP_HIGH  BIT(21)
#define S31_FLASH_PHASES   GENMASK(31, 27)
#define S31_FLASH_RX       (BIT(31) | BIT(28))
#define S31_FLASH_DUMMY    BIT(29)

static u32 s31_nor_capacity(u32 id)
{
	u32 density = id & 0xff;
	u32 manufacturer = (id >> 16) & 0xff;

	/* Only the common 1--16 MiB JEDEC convention fits this 24-bit map. */
	if (id >> 24 || !manufacturer || manufacturer == 0xff ||
	    density < 0x14 || density > 0x18)
		return 0;
	return 1U << density;
}

static int s31_nor_init_geometry(void)
{
	void *spi = (void *)S31_FLASH_SPI1_BASE;
	uintptr_t legacy_addr = readl((void *)rom_spiflash_legacy_data);
	volatile struct rom_sf_legacy_data *legacy;
	u32 ctrl, user, user1, user2, miso_len, data, dummy, id, size;
	bool ready;

	/* The ROM state must remain inside HP SRAM. */
	if ((legacy_addr & 3) || legacy_addr < 0x2f000000U ||
	    legacy_addr > 0x2f080000U - sizeof(*legacy))
		return -1;
	legacy = (volatile struct rom_sf_legacy_data *)legacy_addr;
	dummy = legacy->dummy_len_plus[1];
	if (dummy > 64)
		return -1;
	if (!s31_poll_register(spi + S31_FLASH_CMD, ~0U, 0))
		return -1;

	ctrl = readl(spi + S31_FLASH_CTRL);
	user = readl(spi + S31_FLASH_USER);
	user1 = readl(spi + S31_FLASH_USER1);
	user2 = readl(spi + S31_FLASH_USER2);
	miso_len = readl(spi + S31_FLASH_MISO_LEN);

	/*
	 * RDID: one command byte, no address, three input bytes. As in
	 * ESP-IDF bootloader_read_flash_id(), include the ROM's input delay.
	 * Run before cache/PSRAM setup; restore the controller after RDID.
	 */
	writel(S31_FLASH_WP_HIGH, spi + S31_FLASH_CTRL);
	writel((user & ~S31_FLASH_PHASES) | S31_FLASH_RX |
	       (dummy ? S31_FLASH_DUMMY : 0), spi + S31_FLASH_USER);
	writel((user1 & ~0x3fU) | (dummy ? dummy - 1 : 0),
	       spi + S31_FLASH_USER1);
	writel((7U << 28) | 0x9f, spi + S31_FLASH_USER2);
	writel(23, spi + S31_FLASH_MISO_LEN);
	writel(0, spi + S31_FLASH_W0);
	writel(S31_FLASH_USR, spi + S31_FLASH_CMD);
	ready = s31_poll_register(spi + S31_FLASH_CMD, S31_FLASH_USR, 0);
	data = readl(spi + S31_FLASH_W0);
	writel(ctrl, spi + S31_FLASH_CTRL);
	writel(user, spi + S31_FLASH_USER);
	writel(user1, spi + S31_FLASH_USER1);
	writel(user2, spi + S31_FLASH_USER2);
	writel(miso_len, spi + S31_FLASH_MISO_LEN);
	if (!ready)
		return -1;

	id = ((data & 0xff) << 16) | (data & 0xff00) |
	     ((data >> 16) & 0xff);
	size = s31_nor_capacity(id);
	printf("spl: NOR JEDEC %06x, capacity %u bytes\n", id, size);
	if (!size)
		return -1;
	return esp_rom_spiflash_config_param(id, size, 0x10000, 0x1000,
					   0x100, 0xffff);
}

#define S31_FLASH_CLOCK    0x14
#define S31_FLASH_MOSI_LEN 0x24
#define S31_FLASH_TX       (BIT(31) | BIT(27))

/* SPI0 reads the flash for the cache. */
#define S31_FLASH_SPI0_BASE 0x20500000U
#define S31_FLASH_CLOCK_DIV1 BIT(31)
#define S31_FLASH_CLOCK_DIV4 0x00030103U

#define S31_FLASH_CLKRST   0x20587064U
#define S31_FLASH_CLK_ON   (BIT(0) | BIT(7) | BIT(8))
#define S31_FLASH_CLK_SEL  GENMASK(6, 5)
#define S31_FLASH_CLK_CPLL (2U << 5)
#define S31_FLASH_CLK_DIV  GENMASK(16, 9)
#define S31_FLASH_CLK_DIV4 (3U << 9)

#define S31_NOR_CMD_RDSR1  0x05
#define S31_NOR_CMD_RDSR2  0x35
#define S31_NOR_CMD_WRSR2  0x31
#define S31_NOR_CMD_VSR_WE 0x50	/* the next status write is volatile */
#define S31_NOR_SR1_BUSY   BIT(0)
#define S31_NOR_SR2_QE     BIT(1)

/* Send one command byte, then write or read at most one byte. */
static int s31_nor_command(u32 command, const u8 *tx, u8 *rx)
{
	void *spi = (void *)S31_FLASH_SPI1_BASE;
	u32 ctrl = readl(spi + S31_FLASH_CTRL);
	u32 user = readl(spi + S31_FLASH_USER);
	u32 user2 = readl(spi + S31_FLASH_USER2);
	bool ready;

	if (!s31_poll_register(spi + S31_FLASH_CMD, ~0U, 0))
		return -1;
	writel(S31_FLASH_WP_HIGH, spi + S31_FLASH_CTRL);
	writel((user & ~S31_FLASH_PHASES) |
	       (tx ? S31_FLASH_TX : rx ? S31_FLASH_RX : BIT(31)),
	       spi + S31_FLASH_USER);
	writel((7U << 28) | command, spi + S31_FLASH_USER2);
	writel(7, spi + S31_FLASH_MOSI_LEN);
	writel(7, spi + S31_FLASH_MISO_LEN);
	writel(tx ? *tx : 0, spi + S31_FLASH_W0);
	writel(S31_FLASH_USR, spi + S31_FLASH_CMD);
	ready = s31_poll_register(spi + S31_FLASH_CMD, S31_FLASH_USR, 0);
	if (rx)
		*rx = readl(spi + S31_FLASH_W0) & 0xff;
	writel(ctrl, spi + S31_FLASH_CTRL);
	writel(user, spi + S31_FLASH_USER);
	writel(user2, spi + S31_FLASH_USER2);
	return ready ? 0 : -1;
}

/*
 * Allow four data lines. The volatile write does not wear the status register;
 * the ROM erase functions can store the bit later, which does no harm. Only the
 * GigaDevice layout of the register is known to be on a supported board.
 */
static bool s31_nor_enable_quad(void)
{
	volatile struct rom_sf_legacy_data *legacy =
		(void *)(uintptr_t)readl((void *)rom_spiflash_legacy_data);
	u32 poll;
	u8 status;

	if (((legacy->chip.device_id >> 16) & 0xff) != 0xc8 ||
	    s31_nor_command(S31_NOR_CMD_RDSR2, NULL, &status))
		return false;
	if (status & S31_NOR_SR2_QE)
		return true;
	status |= S31_NOR_SR2_QE;
	if (s31_nor_command(S31_NOR_CMD_VSR_WE, NULL, NULL) ||
	    s31_nor_command(S31_NOR_CMD_WRSR2, &status, NULL))
		return false;
	for (poll = 0; poll < 1000; poll++) {
		if (s31_nor_command(S31_NOR_CMD_RDSR1, NULL, &status))
			return false;
		if (!(status & S31_NOR_SR1_BUSY))
			break;
	}
	return s31_nor_command(S31_NOR_CMD_RDSR2, NULL, &status) == 0 &&
	       (status & S31_NOR_SR2_QE);
}

#define S31_NOR_TEST_ADDR  0x40020000UL	/* the firmware FIT */
#define S31_NOR_TEST_SIZE  0x4000U
#define S31_NOR_TEST_READS 8

/* The caches must not read the flash or write back during the change. */
static void s31_nor_set_read(u32 mode, u32 clock)
{
	u32 dcache, icache0, icache1;

	Cache_WriteBack_All(CACHE_MAP_L1_DCACHE);
	dcache = Cache_Disable_L1_DCache();
	icache0 = Cache_Disable_L1_CORE0_ICache();
	icache1 = Cache_Disable_L1_CORE1_ICache();
	/* Set the divider before the faster source. */
	clrsetbits_le32((void *)(uintptr_t)S31_FLASH_CLKRST, S31_FLASH_CLK_DIV,
			S31_FLASH_CLK_DIV4);
	clrsetbits_le32((void *)(uintptr_t)S31_FLASH_CLKRST, S31_FLASH_CLK_SEL,
			S31_FLASH_CLK_CPLL | S31_FLASH_CLK_ON);
	esp_rom_spiflash_config_readmode(mode);
	if (mode == ESP_ROM_SPIFLASH_QIO_MODE)
		esp_rom_spiflash_select_qio_pins(0, 0);
	writel(clock, (void *)(uintptr_t)(S31_FLASH_SPI0_BASE + S31_FLASH_CLOCK));
	Cache_Enable_L1_CORE1_ICache(icache1);
	Cache_Enable_L1_CORE0_ICache(icache0);
	Cache_Enable_L1_DCache(dcache);
	/* SPL read only this part; a failed mode can leave wrong data here. */
	Cache_Invalidate_Addr(CACHE_MAP_L1_DCACHE, S31_NOR_TEST_ADDR,
			      S31_NOR_TEST_SIZE);
}

/* Read the flash again, not the cache, and compare it with the slow read. */
static bool s31_nor_test(const u32 *expected)
{
	const volatile u32 *data = (const volatile u32 *)S31_NOR_TEST_ADDR;
	u32 i, n;

	for (n = 0; n < S31_NOR_TEST_READS; n++) {
		Cache_Invalidate_Addr(CACHE_MAP_L1_DCACHE, S31_NOR_TEST_ADDR,
				      S31_NOR_TEST_SIZE);
		for (i = 0; i < S31_NOR_TEST_SIZE / 4; i++)
			if (data[i] != expected[i])
				return false;
	}
	return true;
}

/*
 * The ROM reads with one line at 10 MHz. Use 80 MHz from the CPLL (320 MHz),
 * for which ESP-IDF needs no timing tuning, and four lines, or two if the
 * flash does not support four. Use a mode only if the data stays the same;
 * without a firmware FIT there is no data to compare. SPI1 keeps its divider
 * of 4, thus it sends commands at 20 MHz.
 */
static void s31_nor_speed_up(void)
{
	static const struct {
		u32 mode, lines;
	} modes[] = {
		{ ESP_ROM_SPIFLASH_QIO_MODE, 4 },
		{ ESP_ROM_SPIFLASH_DIO_MODE, 2 },
	};
	/* The PSRAM is still empty. */
	u32 *expected = (u32 *)S31_PSRAM_BASE;
	u32 i;

	memcpy(expected, (const void *)S31_NOR_TEST_ADDR, S31_NOR_TEST_SIZE);
	if (expected[0] != cpu_to_be32(FDT_MAGIC)) {
		puts("spl: NOR reads as set by the ROM\n");
		return;
	}
	for (i = s31_nor_enable_quad() ? 0 : 1; i < ARRAY_SIZE(modes); i++) {
		s31_nor_set_read(modes[i].mode, S31_FLASH_CLOCK_DIV1);
		if (s31_nor_test(expected)) {
			printf("spl: NOR reads with %u lines at 80 MHz\n",
			       modes[i].lines);
			return;
		}
	}
	s31_nor_set_read(ESP_ROM_SPIFLASH_SLOWRD_MODE, S31_FLASH_CLOCK_DIV4);
	puts("spl: NOR reads with one line at 20 MHz\n");
}
#endif

/* ROM-armed watchdogs (RTC WDT + super-WDT + MWDT0). Disabled from
 * harts_early_init (start.S, earliest C hook) so the chip doesn't reset a
 * few seconds into SPL.
 */
#define S31_RTC_WDT_BASE 0x20801000
#define S31_TIMG0_BASE   0x20580000
#define S31_WDT_WKEY     0x50D83AA1

#define S31_RTC_WDT_SWD_WPROTECT 0x20
#define S31_RTC_WDT_SWD_CONF     0x1C
#define S31_RTC_WDT_WPROTECT     0x18
#define S31_RTC_WDT_CONFIG0      0x00
#define S31_RTC_WDT_SWD_AUTO_FEED_EN BIT(18)

#define S31_TIMG0_WDT_WPROTECT   0x64
#define S31_TIMG0_WDT_CONFIG0    0x48

void harts_early_init(void)
{
	char *rtc = (char *)S31_RTC_WDT_BASE;
	char *tg0 = (char *)S31_TIMG0_BASE;

	/* super-WDT: auto-feed */
	writel(S31_WDT_WKEY, rtc + S31_RTC_WDT_SWD_WPROTECT);
	writel(readl(rtc + S31_RTC_WDT_SWD_CONF) | S31_RTC_WDT_SWD_AUTO_FEED_EN,
	       rtc + S31_RTC_WDT_SWD_CONF);
	writel(0, rtc + S31_RTC_WDT_SWD_WPROTECT);
	/* RTC WDT: unlock, clear config, re-lock */
	writel(S31_WDT_WKEY, rtc + S31_RTC_WDT_WPROTECT);
	writel(0, rtc + S31_RTC_WDT_CONFIG0);
	writel(0, rtc + S31_RTC_WDT_WPROTECT);
	/* MWDT0 (TIMG0) */
	writel(S31_WDT_WKEY, tg0 + S31_TIMG0_WDT_WPROTECT);
	writel(0, tg0 + S31_TIMG0_WDT_CONFIG0);
	writel(0, tg0 + S31_TIMG0_WDT_WPROTECT);
}

#if IS_ENABLED(CONFIG_ESP32S31_MOSAICO_BOOT_DISPLAY)
static uint32_t s31_panel_read32(void *cookie, uintptr_t address)
{
	return readl((const void *)address);
}

static void s31_panel_write32(void *cookie, uintptr_t address, uint32_t value)
{
	writel(value, (void *)address);
}

/* Only for the reset pins.  The panel needs 150 ms before U-Boot uses it. */
static const struct mosaico_splash_io s31_panel_io = {
	.read32 = s31_panel_read32,
	.write32 = s31_panel_write32,
};
#endif

void spl_board_init(void)
{
	puts("ESP32-S31 SPL active\n");
#if IS_ENABLED(CONFIG_ESP32S31_MOSAICO_BOOT_DISPLAY)
	mosaico_panel_reset_begin(&s31_panel_io);
#endif

#if IS_ENABLED(CONFIG_ESP32S31_NOR_MAP)
	/* ROM slow-read setup with the strapped flash pads. */
	debug("spl: ROM flash attach begin\n");
	esp_rom_spiflash_attach(0, false);
	debug("spl: ROM flash attach done\n");
	if (s31_nor_init_geometry()) {
		puts("spl: NOR geometry setup failed\n");
		hang();
	}
#endif

	/* RAM-only trial: initialise PSRAM before receiving a FIT over UART. */
	debug("spl: cache/mmu begin\n");
	s31_spl_cache_mmu_init();
	debug("spl: cache/mmu done\n");
	debug("spl: PSRAM PMA begin\n");
	s31_spl_pma_psram_rwx();
	debug("spl: PSRAM PMA done\n");
	debug("spl: PSRAM init begin\n");
	if (psram_init()) {
		puts("spl: psram_init failed\n");
		hang();
	}
	if (!s31_psram_size_supported(psram_size_bytes())) {
		puts("spl: PSRAM capacity is too small for this boot map\n");
		hang();
	}

	/* Complete CPU and systimer clock-tree bring-up after PSRAM.
	 */
	s31_spl_cpu_switch_to_cpll();
	s31_spl_systimer_clk_init();
#if IS_ENABLED(CONFIG_ESP32S31_MOSAICO_BOOT_DISPLAY)
	/*
	 * The PSRAM setup and its memory test take more than
	 * MOSAICO_PANEL_RESET_MS.  Add a delay if they become shorter.
	 */
	mosaico_panel_reset_end(&s31_panel_io);
#endif
#if IS_ENABLED(CONFIG_ESP32S31_NOR_MAP)
	s31_nor_speed_up();
#endif
#if IS_ENABLED(CONFIG_ESP32S31_NOR_PROBE)
	/* This probe reads mapped NOR only; it never changes flash state. */
	printf("NOR read probe: offset 00002000 length 00001000 crc32 %08x\n",
	       crc32(0, (const unsigned char *)0x40002000UL, 0x1000));
	printf("NOR read probe: offset 00020000 length 00001000 crc32 %08x\n",
	       crc32(0, (const unsigned char *)0x40020000UL, 0x1000));
#endif
#if IS_ENABLED(CONFIG_ESP32S31_NOR_BOOT)
	puts("ESP32-S31 PSRAM ready; trying NOR then UART FIT\n");
#else
	puts("ESP32-S31 PSRAM ready; waiting for UART FIT\n");
#endif
}

u32 spl_boot_device(void)
{
	return BOOT_DEVICE_UART;
}

#if CONFIG_IS_ENABLED(NOR_SUPPORT)
#define S31_NOR_WINDOW 0x40000000UL
#define S31_NOR_SIZE   0x01000000UL
#define S31_NOR_FIT    0x00020000UL

unsigned long spl_nor_get_uboot_base(void)
{
	return S31_NOR_WINDOW + S31_NOR_FIT;
}

bool spl_nor_get_bounds(ulong *start, ulong *size)
{
	*start = S31_NOR_WINDOW;
	*size = S31_NOR_SIZE;
	return true;
}
#endif

void board_boot_order(u32 *boot_list)
{
#if CONFIG_IS_ENABLED(NOR_SUPPORT) && IS_ENABLED(CONFIG_ESP32S31_NOR_BOOT)
	boot_list[0] = BOOT_DEVICE_NOR;
	boot_list[1] = BOOT_DEVICE_UART;
#else
	boot_list[0] = BOOT_DEVICE_UART;
#endif
}

/* SPL's control dtb is appended to the SPL image at _end. */
int board_fdt_blob_setup(void **fdtp)
{
	*fdtp = (void *)_end;
	return 0;
}

/* The firmware FDT is verified before this board-specific hardware fixup. */
void spl_perform_board_fixups(struct spl_image_info *spl_image)
{
	void *fdt = spl_image->fdt_addr;
	const fdt32_t *old;
	fdt32_t reg[2];
	int node, len;

	if (!fdt || fdt_check_header(fdt))
		goto invalid;
	node = fdt_path_offset(fdt, "/memory@50000000");
	if (node < 0)
		goto invalid;
	old = fdt_getprop(fdt, node, "reg", &len);
	if (!old || len != sizeof(reg) || fdt32_to_cpu(old[0]) != S31_PSRAM_BASE)
		goto invalid;
	reg[0] = cpu_to_fdt32(S31_PSRAM_BASE);
	reg[1] = cpu_to_fdt32(psram_size_bytes());
	if (fdt_setprop_inplace(fdt, node, "reg", reg, sizeof(reg)))
		goto invalid;
	return;
invalid:
	puts("spl: cannot update firmware PSRAM memory bank\n");
	hang();
}
