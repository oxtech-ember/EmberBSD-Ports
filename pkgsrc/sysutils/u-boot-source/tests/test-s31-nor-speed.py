#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Exercise the S31 SPL change to fast NOR reads against a simulated flash."""
import sys
sys.dont_write_bytecode = True
from common import arguments, compile_and_run

args = arguments(__doc__)
text = (args.source / 'board/espressif/esp32s31/spl.c').read_text()
poll = (args.source / 'board/espressif/esp32s31/spl_poll.h').read_text()
board_init = text[text.index('void spl_board_init(void)'):]
order = ['psram_init()', 's31_spl_cpu_switch_to_cpll();', 's31_nor_speed_up();']
assert [board_init.index(x) for x in order] == sorted(board_init.index(x) for x in order)
defines = text[text.index('#define S31_FLASH_SPI1_BASE'):
               text.index('static u32 s31_nor_capacity(')]
code = text[text.index('#define S31_FLASH_CLOCK    0x14'):
            text.index('/* ROM-armed watchdogs')]
code = code[:code.rindex('#endif')]
code = code.replace('0x40020000UL', '((uintptr_t)window)')
source = r'''#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef uint8_t u8;
typedef uint32_t u32;
#define BIT(n) (1U << (n))
#define GENMASK(h, l) ((~0U >> (31 - (h))) & (~0U << (l)))
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#define CACHE_MAP_L1_DCACHE BIT(4)
#define ESP_ROM_SPIFLASH_QIO_MODE 0U
#define ESP_ROM_SPIFLASH_DIO_MODE 2U
#define ESP_ROM_SPIFLASH_SLOWRD_MODE 5U
#define rom_spiflash_legacy_data 0x2f07ffe0U
struct rom_sf_legacy_data { struct { u32 device_id; } chip; };
static u32 flash[0x1000], window[0x1000], ram[0x1000];
#define S31_PSRAM_BASE ((uintptr_t)ram)
#define FDT_MAGIC 0xd00dfeedU
#define cpu_to_be32(x) __builtin_bswap32(x)

static struct rom_sf_legacy_data legacy_data;
static u32 spi0[64], spi1[64], clkrst, mode, caches;
static u8 sr1, sr2;
static bool volatile_enable, quad_locked, stalled, pins;
static u32 first_word = 0xedfe0dd0U, bad_modes, flaky, reads, status_writes;

static u32 *
reg(uintptr_t a)
{
	if (a == 0x20587064U)
		return &clkrst;
	if (a >= 0x20500000U && a < 0x20500100U)
		return &spi0[(a - 0x20500000U) / 4];
	assert(a >= 0x20501000U && a < 0x20501100U);
	return &spi1[(a - 0x20501000U) / 4];
}

/* From the crystal or from the CPLL. */
static u32
core_mhz(void)
{
	const u32 source = ((clkrst >> 5) & 3) == 2 ? 320 : 40;
	const u32 core = source / (((clkrst >> 9) & 0xff) + 1);

	assert(core <= 80);
	return core;
}

static u32
bus_mhz(void)
{
	const u32 core = core_mhz();

	if (spi0[5] == BIT(31))
		return core;
	assert(spi0[5] == 0x30103);
	return core / 4;
}

static void
command(void)
{
	const u32 user = spi1[6], op = spi1[8] & 0xff;

	assert((user & BIT(31)) && (spi1[8] >> 28) == 7);
	assert((spi1[2] & (BIT(24) | BIT(23) | BIT(20) | BIT(14) | BIT(13))) == 0);
	if (op == 0x05 || op == 0x35) {
		assert((user >> 27) == 0x12 && spi1[10] == 7);
		spi1[22] = op == 0x05 ? sr1 : sr2;
		sr1 &= (u8)~1U;
	} else if (op == 0x50) {
		assert((user >> 27) == 0x10);
		volatile_enable = true;
	} else {
		assert(op == 0x31 && volatile_enable && (user >> 27) == 0x11);
		assert(spi1[9] == 7);
		volatile_enable = false;
		status_writes++;
		if (!quad_locked)
			sr2 = (u8)spi1[22];
		sr1 |= 1;
	}
}

static u32
readl(const void *p)
{
	if ((uintptr_t)p == rom_spiflash_legacy_data)
		return 0;
	return *reg((uintptr_t)p);
}

static void
writel(u32 value, void *p)
{
	*reg((uintptr_t)p) = value;
	if ((uintptr_t)p == 0x20587064U)
		core_mhz();	/* never above its limit, also for a moment */
	if ((uintptr_t)p == 0x20501000U && (value & BIT(18))) {
		command();
		if (!stalled)
			spi1[0] = 0;
	}
}

static void
clrsetbits_le32(void *p, u32 c, u32 v)
{
	assert(caches == 0);
	writel((readl(p) & ~c) | v, p);
}

static int
Cache_Invalidate_Addr(u32 map, uintptr_t addr, u32 size)
{
	const u32 mhz = bus_mhz();
	bool good = (bad_modes & BIT(mode)) == 0;

	assert(map == CACHE_MAP_L1_DCACHE && addr == (uintptr_t)window);
	assert(size == sizeof(window) && caches == 7);
	memcpy(window, flash, sizeof(window));
	if (mode == ESP_ROM_SPIFLASH_QIO_MODE && (!(sr2 & 2) || !pins))
		good = false;
	if (mode == ESP_ROM_SPIFLASH_SLOWRD_MODE)
		assert(mhz <= 20);
	if (flaky != 0 && mhz == 80 && ++reads % flaky == 0)
		good = false;
	if (!good)
		window[0xffe] ^= 0x100;
	return 0;
}

static int Cache_WriteBack_All(u32 map) { assert(map && caches == 7); return 0; }
static u32 Cache_Disable_L1_DCache(void) { caches &= ~1U; return 0x55; }
static u32 Cache_Disable_L1_CORE0_ICache(void) { caches &= ~2U; return 0; }
static u32 Cache_Disable_L1_CORE1_ICache(void) { caches &= ~4U; return 0; }
static void Cache_Enable_L1_DCache(u32 a) { assert(a == 0x55); caches |= 1; }
static void Cache_Enable_L1_CORE0_ICache(u32 a) { assert(a == 0); caches |= 2; }
static void Cache_Enable_L1_CORE1_ICache(u32 a) { assert(a == 0); caches |= 4; }
static int esp_rom_spiflash_config_readmode(u32 m) { assert(caches == 0); mode = m; return 0; }
static void esp_rom_spiflash_select_qio_pins(u32 a, u32 b) { assert(a == 0 && b == 0); pins = true; }
'''
source += poll + defines.replace('(uintptr_t)readl', 'readl')
source += code.replace('(void *)(uintptr_t)readl((void *)rom_spiflash_legacy_data)',
                       '&legacy_data')
source += r'''
static void
run(u32 want_mode, u32 want_mhz)
{
	const u32 ctrl = 0x600000, user = 0xc8000000, user2 = 0x70000002;

	memset(spi0, 0, sizeof(spi0));
	memset(spi1, 0, sizeof(spi1));
	spi0[5] = 0x30103;
	spi1[2] = ctrl;
	spi1[6] = user;
	spi1[8] = user2;
	clkrst = 0x181;
	mode = ESP_ROM_SPIFLASH_SLOWRD_MODE;
	caches = 7;
	reads = 0;
	pins = volatile_enable = false;
	for (u32 i = 0; i < ARRAY_SIZE(flash); i++)
		window[i] = flash[i] = i != 0 ? i * 0x9e3779b1U : first_word;
	memset(ram, 0, sizeof(ram));
	s31_nor_speed_up();
	assert(mode == want_mode && bus_mhz() == want_mhz && caches == 7);
	/* The boot goes on with correct data, also after a failed mode. */
	assert(memcmp(window, flash, sizeof(flash)) == 0);
	/* SPI1 keeps the settings that the ROM uses. */
	assert(spi1[2] == ctrl && spi1[6] == user && spi1[8] == user2);
}

int
main(void)
{
	/* A flash that starts without the quad enable bit; other bits stay. */
	legacy_data.chip.device_id = 0xc84018;
	sr2 = 0x40;
	run(ESP_ROM_SPIFLASH_QIO_MODE, 80);
	assert(sr2 == 0x42 && status_writes == 1 && clkrst == 0x7c1);
	/* After a warm reset the bit is still set. */
	run(ESP_ROM_SPIFLASH_QIO_MODE, 80);
	assert(status_writes == 1);
	/* Wrong or unstable data with four lines selects two. */
	bad_modes = BIT(ESP_ROM_SPIFLASH_QIO_MODE);
	run(ESP_ROM_SPIFLASH_DIO_MODE, 80);
	bad_modes = 0;
	flaky = 8;
	run(ESP_ROM_SPIFLASH_SLOWRD_MODE, 20);
	flaky = 0;
	bad_modes = BIT(ESP_ROM_SPIFLASH_QIO_MODE) | BIT(ESP_ROM_SPIFLASH_DIO_MODE);
	run(ESP_ROM_SPIFLASH_SLOWRD_MODE, 20);
	bad_modes = 0;
	/* Without a firmware FIT nothing changes. */
	first_word = 0xffffffff;
	run(ESP_ROM_SPIFLASH_SLOWRD_MODE, 10);
	assert(clkrst == 0x181);
	first_word = 0xedfe0dd0U;
	/* A bit that does not change, and another manufacturer, select two. */
	sr2 = 0;
	quad_locked = true;
	run(ESP_ROM_SPIFLASH_DIO_MODE, 80);
	quad_locked = false;
	status_writes = 0;
	legacy_data.chip.device_id = 0xc22018;
	run(ESP_ROM_SPIFLASH_DIO_MODE, 80);
	assert(status_writes == 0);
	puts("S31 NOR read speed selection and fallback passed");
	return 0;
}
'''
compile_and_run(args, source, cflags=('-Wall', '-Wextra', '-Werror',
                                      '-Wno-unused-function',
                                      '-Wno-int-to-void-pointer-cast',
                                      '-Wno-int-to-pointer-cast'))
