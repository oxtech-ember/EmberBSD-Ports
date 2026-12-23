# SPDX-License-Identifier: GPL-2.0+
#
# Copyright (C) 2026, Espressif Systems (Shanghai) CO LTD

# The SPL (M-mode, pre-OpenSBI) and U-Boot proper (S-mode) share only
# the hash and panel code: each stage has its own cache and fdt hooks.
obj-$(CONFIG_$(PHASE_)SHA256_LEGACY) += sha256.o

ifdef CONFIG_SPL_BUILD
obj-y	+= spl.o
obj-y	+= spl_cache.o
obj-y	+= spl_cache_mmu.o
obj-y	+= spl_clk.o
obj-y	+= spl_psram.o
obj-$(CONFIG_ESP32S31_MOSAICO_BOOT_DISPLAY) += mosaico_splash_core.o
else
obj-y	+= board.o
obj-y	+= cache.o
obj-$(CONFIG_ESP32S31_MOSAICO_PANEL) += mosaico_splash.o mosaico_splash_core.o
obj-$(CONFIG_ESP32S31_MOSAICO_BOOT_DISPLAY) += mosaico_boot_display.o
endif
