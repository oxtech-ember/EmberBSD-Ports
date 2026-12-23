#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Run the ESP32-S31 SHA-256 code of U-Boot on a model of the hash engine."""
import re
import sys
sys.dont_write_bytecode = True
from common import arguments, compile_and_run

args = arguments(__doc__)
board = args.source / 'board/espressif/esp32s31'
source = re.sub(r'^#include .*\n', '', (board / 'sha256.c').read_text(), flags=re.M)
poll = re.sub(r'^#include .*\n', '', (board / 'spl_poll.h').read_text(), flags=re.M)
generic = re.sub(r'^#include .*\n', '', (args.source / 'lib/sha256.c').read_text(), flags=re.M)

program = r'''
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t u32;
#define SHA256_DER_LEN 19
#define SHA256_SUM_LEN 32
#define CHUNKSZ_SHA256 65536
#define CONFIG_IS_ENABLED(x) 0
#define IS_ENABLED(x) 0
#undef __weak
#define __weak __attribute__((weak))
#undef __section
#define __section(name)
#define BIT(n) (1U << (n))
#define cpu_to_be32(x) __builtin_bswap32(x)
#define be32_to_cpu(x) __builtin_bswap32(x)
typedef struct { uint32_t total[2], state[8]; uint8_t buffer[64]; } sha256_context;
static inline void schedule(void) { }
static u32 get_unaligned(const void *p) { u32 v; memcpy(&v, p, 4); return v; }
/* The board code replaces this name, so keep both. */
#define sha256_process library_process
''' + generic + r'''
#undef sha256_process

enum { GOOD, WRONG, HANGS, HANGS_LATER } engine;
static uint32_t clock_reg, mode, h[8], m[16];
static uint8_t copy[64];
static unsigned int busy, blocks_done, touches;

static uint32_t
readl(const void *reg)
{
	uintptr_t a = (uintptr_t)reg;

	touches++;
	if (a == 0x20587058U)
		return clock_reg;
	assert((clock_reg & 0xc0) == 0x40 && (clock_reg & 0x28802) == 0);
	if (a == 0x20509018U) {
		if (engine == HANGS || (engine == HANGS_LATER && blocks_done > 5))
			return 1;
		return busy != 0 ? busy-- : 0;
	}
	assert(a >= 0x20509040U && a < 0x20509060U && busy == 0);
	return h[(a - 0x20509040U) / 4] ^ (engine == WRONG);
}

static void
writel(uint32_t value, void *reg)
{
	uintptr_t a = (uintptr_t)reg;

	touches++;
	if (a == 0x20587058U) {
		clock_reg = value;
		return;
	}
	assert((clock_reg & 0xc0) == 0x40 && (clock_reg & 0x28802) == 0);
	if (a == 0x20509000U)
		mode = value;
	else if (a >= 0x20509040U && a < 0x20509060U) {
		assert(busy == 0);
		h[(a - 0x20509040U) / 4] = value;
	} else if (a >= 0x20509080U && a < 0x205090c0U)
		m[(a - 0x20509080U) / 4] = value;	/* also when busy */
	else {
		sha256_context ctx;
		unsigned int i;

		assert(a == 0x20509014U && value == 1 && mode == 2 && busy == 0);
		memcpy(copy, m, sizeof(copy));
		for (i = 0; i < 8; i++)
			ctx.state[i] = __builtin_bswap32(h[i]);
		sha256_process_generic(&ctx, copy, 1);
		for (i = 0; i < 8; i++)
			h[i] = __builtin_bswap32(ctx.state[i]);
		blocks_done++;
		busy = 3;
	}
}
#define __raw_writel writel
''' + poll + source + r'''
int
main(void)
{
	static uint8_t data[64 * 40 + 1];
	sha256_context a, b;
	unsigned int i, offset;

	for (i = 0; i < sizeof(data); i++)
		data[i] = i * 7 + (i >> 8);
	for (engine = GOOD; engine <= HANGS_LATER; engine++) {
		s31_sha_state = S31_SHA_UNKNOWN;
		clock_reg = 0x28882;
		blocks_done = busy = 0;
		for (offset = 0; offset < 2; offset++) {
			sha256_starts(&a);
			b = a;
			sha256_process(&a, data + offset, 0);
			for (i = 1; i <= 8; i++) {
				sha256_process(&a, data + offset, i);
				sha256_process_generic(&b, data + offset, i);
				assert(memcmp(a.state, b.state, sizeof(a.state)) == 0);
			}
		}
		assert(s31_sha_state ==
		    (engine == GOOD ? S31_SHA_GOOD : S31_SHA_BAD));
		/* A faulty engine is not used again. */
		touches = 0;
		sha256_process(&a, data, 1);
		assert((touches != 0) == (engine == GOOD));
	}
	puts("S31 hash engine, its self test and the software fallback passed");
	return 0;
}
'''
compile_and_run(args, program, cflags=('-Wall', '-Wno-unused-function',
                                       '-Wno-int-to-void-pointer-cast'))
