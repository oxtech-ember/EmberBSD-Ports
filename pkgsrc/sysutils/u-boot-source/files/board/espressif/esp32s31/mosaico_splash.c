// SPDX-License-Identifier: GPL-2.0+
/*
 * MMIO and timing for the Mosaico panel and its optional diagnostic command.
 */

#include <command.h>
#include <linux/bitops.h>
#include <linux/errno.h>
#include <linux/delay.h>
#include <asm/io.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

#include "mosaico_splash_core.h"

static uint32_t
mosaico_read32(void *cookie, uintptr_t address)
{
	(void)cookie;
	return readl((const void *)address);
}

static void
mosaico_write32(void *cookie, uintptr_t address, uint32_t value)
{
	(void)cookie;
	writel(value, (void *)address);
}

static uint32_t
mosaico_time_ms(void *cookie)
{
	(void)cookie;
	return (uint32_t)get_timer(0);
}

static void
mosaico_delay_us(void *cookie, uint32_t usec)
{
	(void)cookie;
	udelay(usec);
}

#define S31_SYSTIMER		0x20399000UL
#define S31_SYSTIMER_UNIT0_OP	(S31_SYSTIMER + 0x04)
#define S31_SYSTIMER_UPDATE	BIT(30)
#define S31_SYSTIMER_VALID	BIT(29)
#define S31_SYSTIMER_UNIT0_LOW	(S31_SYSTIMER + 0x44)
#define S31_SYSTIMER_MHZ	16

/* Milliseconds after the start of the system timer in SPL, 0 if unknown. */
uint32_t
mosaico_system_time_ms(void)
{
	unsigned int poll;

	writel(S31_SYSTIMER_UPDATE, (void *)S31_SYSTIMER_UNIT0_OP);
	for (poll = 0; poll < 1000; poll++)
		if (readl((const void *)S31_SYSTIMER_UNIT0_OP) &
		    S31_SYSTIMER_VALID)
			return readl((const void *)S31_SYSTIMER_UNIT0_LOW) /
			    (S31_SYSTIMER_MHZ * 1000);
	return 0;
}

const struct mosaico_splash_io mosaico_panel_io = {
	.read32 = mosaico_read32,
	.write32 = mosaico_write32,
	.time_ms = mosaico_time_ms,
	.delay_us = mosaico_delay_us,
};

#if IS_ENABLED(CONFIG_ESP32S31_MOSAICO_SPLASH)
static int do_mosaico_splash(struct cmd_tbl *cmdtp, int flag, int argc,
    char *const argv[])
{
	int error;

	(void)cmdtp;
	(void)flag;
	if (argc != 2 || strcmp(argv[1], "red") != 0)
		return CMD_RET_USAGE;

	error = mosaico_splash_run(&mosaico_panel_io, 0xf800);
	if (error != 0) {
		printf("Mosaico splash diagnostic failed (%d)\n", error);
		return CMD_RET_FAILURE;
	}
	puts("Mosaico red-field diagnostic sent\n");
	return CMD_RET_SUCCESS;
}

U_BOOT_CMD(
	mosaicosplash, 2, 0, do_mosaico_splash,
	"send a solid-color field to the Mosaico LCD (diagnostic only)",
	"red"
);
#endif
