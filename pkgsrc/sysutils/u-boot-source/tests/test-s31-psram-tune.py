#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Exercise the S31 SPL PSRAM timing tuning against a simulated memory."""
import sys
sys.dont_write_bytecode = True
from common import arguments, compile_and_run

args = arguments(__doc__)
board = args.source / 'board/espressif/esp32s31'
poll = (board / 'spl_poll.h').read_text()
psram = (board / 'spl_psram.c').read_text()
init = psram[psram.index('int psram_init(void)'):]
order = ['psram_pin_init()', 'psram_set_phase(0)',
         'psram_set_delay(PSRAM_DELAY_NONE)', 'psram_mode_reg_init()', 'psram_tune()', 'psram_axi_config()',
         'psram_mmu_map(', 'psram_memory_test(', 'flush_dcache_range(',
         'psram_set_safe_speed();\n		if', 'psram_autoload_enable(']
assert [init.index(x) for x in order] == sorted(init.index(x) for x in order)
psram = psram[psram.index('/* The shared SPL clock setup'):
              psram.index('int psram_init(void)')]
source = r'''#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#define debug(...) ((void)0)
#define BIT(n) (1U << (n))
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#define DIV_ROUND_UP(a, b) (((a) + (b) - 1) / (b))
#define PSRAM_VADDR_START 0x50000000UL
#define PINS 0x20584000U
#define MSPI0 0x20502000U
#define MSPI1 0x20503000U
#define CACHE 0x2C000000U
static u32 pins[32], mspi0[1024], mspi1[64], cache[0x154 / 4], other;
static u8 memory[1024];
static u32 good_phases, good_delays, checks, transfers;
static int flaky_delay = -1;
static u32 stall_after;
static bool write_fails;

static u32 *
reg(uintptr_t a)
{
	if (a >= PINS && a < PINS + sizeof(pins))
		return &pins[(a - PINS) / 4];
	if (a >= MSPI0 && a < MSPI0 + sizeof(mspi0))
		return &mspi0[(a - MSPI0) / 4];
	if (a >= MSPI1 && a < MSPI1 + sizeof(mspi1))
		return &mspi1[(a - MSPI1) / 4];
	if (a >= CACHE && a < CACHE + sizeof(cache))
		return &cache[(a - CACHE) / 4];
	return &other;
}

/* The point that the pin registers select, or -1 if they do not agree. */
static int
delay_point(void)
{
	const u32 dqs = pins[0x3c / 4];
	const u32 data = (pins[0x1c / 4] >> 4) & 15;
	unsigned int i;

	if (((dqs >> 7) & 15) != ((dqs >> 18) & 15))
		return -1;
	for (i = 0x1c; i <= 0x44; i += 4)
		if (i != 0x3c && ((pins[i / 4] >> 4) & 15) != data)
			return -1;
	if (((dqs >> 7) & 15) != 0)
		return data != 0 ? -1 : (int)(15 - ((dqs >> 7) & 15));
	return 15 + data;
}

static bool
reads_correctly(void)
{
	const u32 clock = mspi1[0x14 / 4];
	const u32 divisor = ((clock >> 16) & 0xff) + 1;
	const int point = delay_point();

	assert((mspi1[0xd4 / 4] & BIT(1)) == 0);
	if (divisor != 2)
		return true;
	assert(point >= 0);
	if (point == flaky_delay && ++checks % 7 == 0)
		return false;
	return (good_phases & BIT((pins[0x3c / 4] >> 1) & 3)) != 0 &&
	    (good_delays & BIT(point)) != 0;
}

static void
transfer(void)
{
	const u32 user = mspi1[0x18 / 4], addr = mspi1[0x04 / 4];
	const u32 cmd = mspi1[0x20 / 4] & 0xffff;
	u32 n;

	/* Only the PSRAM is selected during the transfer. */
	assert((mspi1[0x34 / 4] & 3) == 1);
	transfers++;
	if (user & BIT(27)) {
		n = (mspi1[0x24 / 4] + 1) / 8;
		assert(cmd == 0x8080 && n == 64 && addr + n <= sizeof(memory));
		assert((mspi1[0x1c / 4] & 63) + 1 == 16);
		memcpy(memory + addr, &mspi1[0x58 / 4], n);
		if (write_fails)
			memory[addr] ^= 1;
	}
	if (user & BIT(28)) {
		n = (mspi1[0x28 / 4] + 1) / 8;
		assert(cmd == 0x0000 && n == 64 && addr + n <= sizeof(memory));
		assert((mspi1[0x1c / 4] & 63) + 1 == 34);
		memcpy(&mspi1[0x58 / 4], memory + addr, n);
		if (!reads_correctly())
			mspi1[0x58 / 4 + transfers % 16] ^= 0x100;
	}
}

static u32
readl(const void *p)
{
	return *reg((uintptr_t)p);
}

static void
writel(u32 value, void *p)
{
	*reg((uintptr_t)p) = value;
	if ((uintptr_t)p == MSPI1 && (value & BIT(18))) {
		transfer();
		if (stall_after == 0 || transfers < stall_after)
			mspi1[0] = 0;
	}
}

static void setbits_le32(void *p, u32 v) { writel(readl(p) | v, p); }
static void clrbits_le32(void *p, u32 v) { writel(readl(p) & ~v, p); }
static void
clrsetbits_le32(void *p, u32 c, u32 v)
{
	writel((readl(p) & ~c) | v, p);
}
__attribute__((unused)) static void
invalidate_icache_range(unsigned long a, unsigned long b)
{
	(void)a;
	(void)b;
}
'''
source += poll
source += psram
source += r'''
static int
run(u32 phases, u32 delays)
{
	int result;

	/* The reset drive is 4; a pull-up from old firmware must go. */
	memset(pins, 0, sizeof(pins));
	pins[0x3c / 4] = 4U << 15 | BIT(13);
	memset(mspi0, 0, sizeof(mspi0));
	memset(mspi1, 0, sizeof(mspi1));
	memset(memory, 0, sizeof(memory));
	good_phases = phases;
	good_delays = delays;
	transfers = checks = 0;
	psram_pin_init();
	psram_ctrlr_init();
	assert(mspi1[0x14 / 4] == 0x30103 && mspi0[0x50 / 4] == 0x30103);
	spi1_set_op_mode_opi_dtr();
	result = psram_tune();
	if (result != 0) {
		psram_set_safe_speed();
		assert(mspi1[0x14 / 4] == 0x30103 && mspi0[0x50 / 4] == 0x30103);
		assert(delay_point() == 15 && (pins[0x3c / 4] & 6) == 0);
	} else {
		assert(mspi1[0x14 / 4] == 0x10001 && mspi0[0x50 / 4] == 0x10001);
	}
	/* The drive strengths, DQS pull-up and DQS power stay as set. */
	assert((pins[0x3c / 4] & 0x3f001) == 0x10001 &&
	    (pins[0x1c / 4] & 0x7000) == 0x2000);
	return result;
}

int
main(void)
{
	static u32 ram[PSRAM_TEST_WORDS];

	/* First good phase, middle of the longest good range. */
	assert(run(0xc, 0x003ffc00) == 0);
	assert(((pins[0x3c / 4] >> 1) & 3) == 2 && delay_point() == 15);
	assert(run(0xf, 0x7fffffff) == 0 && delay_point() == 15);
	assert(((pins[0x3c / 4] >> 1) & 3) == 0);
	assert(run(0x2, 0x7f00801f) == 0 && delay_point() == 27);
	assert(((pins[0x3c / 4] >> 1) & 3) == 1);
	/* The end of the table can hold the longest range. */
	assert(run(0xf, 0x7f008000) == 0 && delay_point() == 27);
	assert(((pins[0x1c / 4] >> 4) & 15) == 12);
	assert(run(0xf, 0x0000803f) == 0 && delay_point() == 2);
	assert(((pins[0x3c / 4] >> 7) & 15) == 13);
	/* A point that fails only sometimes does not count as good. */
	flaky_delay = 12;
	assert(run(0xf, 0x0000ff00) != 0);
	assert(run(0xf, 0x0003ff00) == 0 && delay_point() == 15);
	flaky_delay = -1;
	/* A narrow range, no range and a wrong phase select 125 MHz. */
	assert(run(0xf, 0x0001e000) != 0);
	assert(run(0xf, 0x0001f000) == 0 && delay_point() == 14);
	assert(run(0xf, 0) != 0 && run(0, 0x7fffffff) != 0);
	write_fails = true;
	assert(run(0xf, 0x7fffffff) != 0);
	write_fails = false;
	/* A controller that stops responding does not stop the boot here. */
	for (stall_after = 1; stall_after < 40; stall_after += 6)
		assert(run(0xf, 0x7fffffff) != 0);
	stall_after = 0;
	assert(psram_memory_test(ram) == 0);
	/* Autoload has the size of the memory, only for data and on a miss. */
	psram_autoload_enable(16U << 20);
	assert(cache[0x13c / 4] == 0x50000000 && cache[0x140 / 4] == 16U << 20);
	assert(cache[0x138 / 4] == 0x101);
	assert(cache[0xe8 / 4] == 0 && cache[0xfc / 4] == 0);
	puts("S31 PSRAM timing tuning and fallback passed");
	return 0;
}
'''
compile_and_run(args, source, cflags=('-Wall', '-Wextra', '-Werror',
                                      '-Wno-unused-function',
                                      '-Wno-unused-but-set-global',
                                      '-Wno-int-to-void-pointer-cast'))
