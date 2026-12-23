#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Exercise the production S31 Mosaico boot display renderer."""
import struct
import sys
import tempfile
import zlib
from pathlib import Path
from shutil import copyfile

sys.dont_write_bytecode = True
from common import arguments, compile_and_run


def configure(parser):
    parser.add_argument('--preview', type=Path,
                        help='write the rendered framebuffer as a PNG')


args = arguments(__doc__, configure)
if not (args.source / 'include/video_font_8x16.h').is_file():
    raise SystemExit('selected U-Boot source has no real 8x16 font header')

program = r'''#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <video_font_8x16.h>
#include "mosaico_boot_display.c"

#define WIDTH 480U
#define HEIGHT 480U
#define STRIDE (WIDTH * 2U)
#define PIXELS (WIDTH * HEIGHT * 2U)

struct global_data test_gd;
struct global_data *gd = &test_gd;
static uint32_t mock_time(void *);
static void mock_delay(void *, uint32_t);
const struct mosaico_splash_io mosaico_panel_io = {
	.time_ms = mock_time,
	.delay_us = mock_delay,
};

static uint8_t framebuffer[PIXELS];
static unsigned int pair_calls, run_calls, fail_pair;
static int panel_error;

/* The time of the mock in milliseconds, and the end of each wait. */
static unsigned int now, system_time, wakes, reset_begins, reset_time, wake_time;
static bool reset_done;

static uint32_t
mock_time(void *cookie)
{
	(void)cookie;
	return now;
}

static void
mock_delay(void *cookie, uint32_t usec)
{
	(void)cookie;
	assert(usec % 1000 == 0);
	now += usec / 1000;
}

uint32_t
mosaico_system_time_ms(void)
{
	return system_time;
}

void
mosaico_panel_reset_begin(const struct mosaico_splash_io *io)
{
	(void)io;
	reset_begins++;
	reset_time = now;
}

void
mosaico_panel_reset_end(const struct mosaico_splash_io *io)
{
	(void)io;
	assert(now - reset_time >= MOSAICO_PANEL_RESET_MS);
	reset_time = now;
}

bool
mosaico_panel_reset_ended(const struct mosaico_splash_io *io)
{
	(void)io;
	return reset_done;
}

int
mosaico_panel_wake(const struct mosaico_splash_io *io)
{
	(void)io;
	assert(now - reset_time >= MOSAICO_PANEL_READY_MS);
	wakes++;
	wake_time = now;
	return panel_error ? -1 : 0;
}

int
mosaico_panel_start(const struct mosaico_splash_io *io, uint16_t color)
{
	(void)io;
	(void)color;
	assert(now - wake_time >= MOSAICO_PANEL_WAKE_MS);
	run_calls++;
	memset(framebuffer, 0, sizeof(framebuffer));
	return 0;
}

int
mosaico_splash_write_pair(const struct mosaico_splash_io *io,
	unsigned int x, unsigned int y, unsigned int width,
	const uint8_t *pixels)
{
	(void)io;
	assert(pixels != NULL && width != 0 && (width & 3U) == 0);
	assert(x <= WIDTH - width && y <= HEIGHT - 2U && (y & 1U) == 0);
	pair_calls++;
	if (fail_pair != 0 && pair_calls == fail_pair)
		return -1;
	memcpy(framebuffer + y * STRIDE + x * 2U, pixels, width * 2U);
	memcpy(framebuffer + (y + 1U) * STRIDE + x * 2U,
	    pixels + width * 2U, width * 2U);
	return 0;
}

static void
put_pixel(uint8_t *image, unsigned int x, unsigned int y, uint16_t color)
{
	size_t offset = y * STRIDE + x * 2U;

	image[offset] = color >> 8;
	image[offset + 1U] = color;
}

static void
expected_logo(uint8_t *image)
{
	unsigned int x, y;

	for (y = 0; y < BOOT_LOGO_HEIGHT * LOGO_SCALE; y++) {
		for (x = 0; x < BOOT_LOGO_WIDTH * LOGO_SCALE; x++) {
			unsigned int pixel = (y / LOGO_SCALE) * BOOT_LOGO_WIDTH +
			    x / LOGO_SCALE;
			uint8_t packed = boot_logo_pixels[pixel / 2U];
			uint16_t color = boot_logo_palette[(pixel & 1U) ?
			    packed & 15U : packed >> 4];

			put_pixel(image, (WIDTH - BOOT_LOGO_WIDTH * LOGO_SCALE) / 2U +
			    x, 64U + y, color);
		}
	}
}

static void
expected_text(uint8_t *image, const char *text, unsigned int top,
	uint16_t foreground)
{
	size_t length = strlen(text);
	unsigned int left, col, row, sx, sy;

	assert(length <= TEXT_WIDTH / (8U * FONT_SCALE));
	for (row = 0; row < 16U * FONT_SCALE; row++)
		memset(image + (top + row) * STRIDE +
		    (WIDTH - TEXT_WIDTH) / 2U * 2U, 0, TEXT_WIDTH * 2U);
	left = (TEXT_WIDTH - (unsigned int)length * 8U * FONT_SCALE) / 2U;
	for (row = 0; row < 16U; row++) {
		for (col = 0; col < length * 8U; col++) {
			unsigned char ch = (unsigned char)text[col / 8U];
			uint16_t color = (video_fontdata_8x16[ch * 16U + row] &
			    (0x80U >> (col & 7U))) ? foreground : 0;

			for (sy = 0; sy < FONT_SCALE; sy++) {
				for (sx = 0; sx < FONT_SCALE; sx++) {
					put_pixel(image, (WIDTH - TEXT_WIDTH) / 2U + left +
					    col * FONT_SCALE + sx,
					    top + row * FONT_SCALE + sy, color);
				}
			}
		}
	}
}

static void
assert_frame(const uint8_t *expected)
{
	assert(memcmp(framebuffer, expected, PIXELS) == 0);
}

/* SPL ended the reset "elapsed" ms ago, or did not do it. */
static void
init_display(bool from_spl, unsigned int elapsed)
{
	display_state = DISPLAY_OFF;
	pair_calls = run_calls = wakes = reset_begins = 0;
	now = 1000;
	reset_done = from_spl;
	system_time = elapsed;
	reset_time = now - elapsed;
	mosaico_boot_display_init();
	assert(wakes == 1 && run_calls == 0 && pair_calls == 0);
	assert(reset_begins == (from_spl ? 0U : 1U));
}

int
main(int argc, char **argv)
{
	uint8_t expected[PIXELS];
	unsigned int before;
	FILE *preview;

	assert(argc == 2);

	/* The complete reset, a part of the wait, and no wait. */
	init_display(false, 0);
	assert(now == 1160);
	init_display(true, 100);
	assert(now == 1050);
	init_display(true, 151);
	assert(now == 1000);

	/* The other boot stages do not touch the panel or wait for it. */
	test_gd.flags = 0;
	show_boot_progress(BOOTSTAGE_ID_RUN_OS);
	test_gd.flags = GD_FLG_RELOC;
	show_boot_progress(99);
	show_boot_progress(BOOTSTAGE_ID_BOOTM_START);
	show_boot_progress(BOOTSTAGE_ID_KERNEL_LOADED);
	assert(run_calls == 0 && pair_calls == 0 && now == 1000);

	/* The first message also draws the logo, after the wait of the panel. */
	show_boot_progress(BOOTSTAGE_ID_RUN_OS);
	assert(run_calls == 1 && pair_calls == 140U && now == 1061);
	memset(expected, 0, PIXELS);
	expected_logo(expected);
	expected_text(expected, "EmberBSD", 296U, 0xffffU);
	expected_text(expected, "Starting kernel", 356U, 0xfd8aU);
	assert_frame(expected);
	before = pair_calls;
	show_boot_progress(-1);
	expected_text(expected, "Boot error - see UART", 356U, 0xf986U);
	assert(run_calls == 1 && pair_calls == before + 16U);
	assert_frame(expected);

	/* An error before the kernel starts also shows the logo.  No wait. */
	init_display(true, 200);
	now += 500;
	show_boot_progress(-1);
	assert(run_calls == 1 && now == 1500);
	assert_frame(expected);

	/* Panel or transfer failure disables display output without stopping boot. */
	panel_error = 1;
	init_display(true, 200);
	show_boot_progress(BOOTSTAGE_ID_RUN_OS);
	assert(run_calls == 0 && pair_calls == 0);
	panel_error = 0;
	fail_pair = 1;
	init_display(true, 200);
	show_boot_progress(BOOTSTAGE_ID_RUN_OS);
	assert(run_calls == 1 && pair_calls == 1);
	show_boot_progress(-1);
	assert(run_calls == 1 && pair_calls == 1);

	/* Re-render a real stage and export exactly the bytes sent to the mock. */
	fail_pair = 0;
	init_display(true, 200);
	show_boot_progress(BOOTSTAGE_ID_RUN_OS);
	expected_text(expected, "Starting kernel", 356U, 0xfd8aU);
	assert_frame(expected);
	preview = fopen(argv[1], "wb");
	assert(preview != NULL);
	assert(fwrite(framebuffer, 1, PIXELS, preview) == PIXELS);
	assert(fclose(preview) == 0);
	puts("S31 Mosaico boot display pixels, stages and fail-open passed");
	return 0;
}
'''


def png_chunk(kind, data):
    return (struct.pack('>I', len(data)) + kind + data +
            struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff))


def write_preview(raw, destination):
    if len(raw) != 480 * 480 * 2:
        raise ValueError('mock renderer produced an unexpected framebuffer size')
    pixels = bytearray()
    for offset in range(0, len(raw), 2):
        value = (raw[offset] << 8) | raw[offset + 1]
        red = (value >> 11) & 0x1f
        green = (value >> 5) & 0x3f
        blue = value & 0x1f
        pixels.extend(((red * 255 + 15) // 31,
                       (green * 255 + 31) // 63,
                       (blue * 255 + 15) // 31))
    rows = b''.join(b'\0' + pixels[y * 480 * 3:(y + 1) * 480 * 3]
                    for y in range(480))
    header = struct.pack('>IIBBBBB', 480, 480, 8, 2, 0, 0, 0)
    output = (b'\x89PNG\r\n\x1a\n' + png_chunk(b'IHDR', header) +
              png_chunk(b'IDAT', zlib.compress(rows, 9)) +
              png_chunk(b'IEND', b''))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)


with tempfile.TemporaryDirectory(prefix='s31-boot-display-') as directory:
    temp = Path(directory)
    stub = temp / 'stub'
    (stub / 'asm').mkdir(parents=True)
    (stub / 'linux').mkdir()
    font = temp / 'font'
    font.mkdir()
    copyfile(args.source / 'include/video_font_8x16.h',
             font / 'video_font_8x16.h')
    copyfile(args.source / 'include/video_font_data.h',
             font / 'video_font_data.h')
    (stub / 'asm/global_data.h').write_text('''#ifndef TEST_GLOBAL_DATA_H
#define TEST_GLOBAL_DATA_H
struct global_data { unsigned long flags; };
extern struct global_data *gd;
#define DECLARE_GLOBAL_DATA_PTR extern struct global_data *gd
#define GD_FLG_RELOC (1UL << 1)
#endif
''')
    (stub / 'bootstage.h').write_text('''#define BOOTSTAGE_ID_BOOTM_START 11
#define BOOTSTAGE_ID_KERNEL_LOADED 12
#define BOOTSTAGE_ID_RUN_OS 13
''')
    (stub / 'linux/string.h').write_text('#include <string.h>\n')
    raw_path = temp / 'framebuffer.rgb565'
    compile_and_run(
        args, program,
        include=(stub, font,
                 args.source / 'board/espressif/esp32s31'),
        cflags=('-Wall', '-Wextra', '-Werror'),
        run_args=(raw_path,))
    if args.preview is not None:
        write_preview(raw_path.read_bytes(), args.preview)
        print(f'PNG preview written: {args.preview}')
