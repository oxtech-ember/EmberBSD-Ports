$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for zune-jpeg-0.5.17 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/zune-jpeg-0.5.17/src/color_convert/neon64.rs.orig
+++ ../vendor/zune-jpeg-0.5.17/src/color_convert/neon64.rs
@@ -9,7 +9,7 @@
 //! Aarch64 color conversion routines
 //! NEON is mandatory on aarch64.
 
-#![cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+#![cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
 use core::arch::aarch64::{
     int16x8_t, uint8x16_t, uint8x16x3_t, uint8x16x4_t, vaddq_s16, vcombine_s16, vcreate_s16,
     vdupq_n_s16, vdupq_n_u8, vget_low_s16, vld1q_s16, vmlal_high_laneq_s16, vmlal_laneq_s16,
