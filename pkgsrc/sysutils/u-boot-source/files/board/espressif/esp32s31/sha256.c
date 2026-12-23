// SPDX-License-Identifier: GPL-2.0+
/*
 * SHA-256 blocks with the hash accelerator of the ESP32-S31.
 *
 * The register sequence follows ESP-IDF components/esp_hal_security
 * (sha_hal.c and esp32s31/include/hal/sha_ll.h).  The processor writes each
 * block, so no DMA and no cache operation is necessary.
 */

#include <asm/io.h>
#include <asm/unaligned.h>
#include <linux/bitops.h>
#include <linux/kernel.h>
#include <u-boot/sha256.h>

#include "spl_poll.h"

#define S31_CRYPTO_CTRL		((void *)0x20587058U)
#define S31_CRYPTO_SHA_CLK	BIT(6)
#define S31_CRYPTO_SHA_RST	BIT(7)
/* The engine stays in reset with one of these: crypto, DS, HMAC, ECDSA. */
#define S31_CRYPTO_PARENT_RST	(BIT(1) | BIT(11) | BIT(15) | BIT(17))

#define S31_SHA_REG(offset)	((void *)(0x20509000U + (offset)))
#define S31_SHA_MODE		S31_SHA_REG(0x00)
#define S31_SHA_MODE_SHA256	2
#define S31_SHA_CONTINUE	S31_SHA_REG(0x14)
#define S31_SHA_BUSY		S31_SHA_REG(0x18)
#define S31_SHA_H(word)		S31_SHA_REG(0x40 + 4 * (word))
#define S31_SHA_M(word)		S31_SHA_REG(0x80 + 4 * (word))

/* Not in the BSS, which U-Boot clears during its relocation. */
static enum { S31_SHA_UNKNOWN, S31_SHA_GOOD, S31_SHA_BAD } s31_sha_state
	__section(".data") = S31_SHA_UNKNOWN;

/* Continue the hash of "state".  Leave it unchanged after an error. */
static bool s31_sha_blocks(u32 *state, const unsigned char *data,
			   unsigned int blocks)
{
	unsigned int i;

	writel(S31_SHA_MODE_SHA256, S31_SHA_MODE);
	for (i = 0; i < 8; i++)
		writel(cpu_to_be32(state[i]), S31_SHA_H(i));
	for (; blocks; blocks--, data += 64) {
		/* The engine takes a copy, so fill the next block meanwhile. */
		for (i = 0; i < 16; i++)
			__raw_writel(get_unaligned((const u32 *)data + i),
				     S31_SHA_M(i));
		if (!s31_poll_register(S31_SHA_BUSY, ~0U, 0))
			return false;
		writel(1, S31_SHA_CONTINUE);
	}
	if (!s31_poll_register(S31_SHA_BUSY, ~0U, 0))
		return false;
	for (i = 0; i < 8; i++)
		state[i] = be32_to_cpu(readl(S31_SHA_H(i)));
	return true;
}

/*
 * Hash a message of three blocks before the first use, so that a fault costs
 * only time.  More than one block also tests the overlap of two blocks.
 */
static bool s31_sha_start(void)
{
	/* The state after data[i] = i * 37 + 11, without the padding. */
	static const u32 expected[8] = {
		0x5d5065b7, 0x19d4f096, 0x8a176781, 0x3dd88b27,
		0xd3f6fb11, 0x128e5f65, 0x035b835f, 0xb1db67d3,
	};
	unsigned char data[3 * 64];
	sha256_context ctx;
	unsigned int i;
	u32 control;

	control = readl(S31_CRYPTO_CTRL) & ~S31_CRYPTO_PARENT_RST;
	control |= S31_CRYPTO_SHA_CLK;
	writel(control | S31_CRYPTO_SHA_RST, S31_CRYPTO_CTRL);
	writel(control & ~S31_CRYPTO_SHA_RST, S31_CRYPTO_CTRL);

	for (i = 0; i < sizeof(data); i++)
		data[i] = i * 37 + 11;
	sha256_starts(&ctx);
	if (!s31_sha_blocks(ctx.state, data, 3))
		return false;
	for (i = 0; i < 8; i++)
		if (ctx.state[i] != expected[i])
			return false;
	return true;
}

void sha256_process(sha256_context *ctx, const unsigned char *data,
		    unsigned int blocks)
{
	if (!blocks)
		return;
	if (s31_sha_state == S31_SHA_UNKNOWN)
		s31_sha_state = s31_sha_start() ? S31_SHA_GOOD : S31_SHA_BAD;
	if (s31_sha_state == S31_SHA_GOOD) {
		if (s31_sha_blocks(ctx->state, data, blocks))
			return;
		s31_sha_state = S31_SHA_BAD;
	}
	sha256_process_generic(ctx, data, blocks);
}
