$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for zune-jpeg-0.5.17 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/zune-jpeg-0.5.17/src/upsampler/neon.rs.orig
+++ ../vendor/zune-jpeg-0.5.17/src/upsampler/neon.rs
@@ -6,13 +6,13 @@
  * You can redistribute it or modify it under terms of the MIT, Apache License or Zlib license
  */
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 use core::arch::aarch64::{
     int16x8_t, vaddq_s16, vdupq_n_s16, vextq_s16, vld1q_s16, vrshrq_n_s16, vshlq_n_s16,
     vshrq_n_s16, vst1q_s16, vzip1q_s16, vzip2q_s16
 };
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[target_feature(enable = "neon")]
 pub unsafe fn upsample_horizontal_neon(
     input: &[i16], _in_near: &[i16], _in_far: &[i16], _scratch: &mut [i16], output: &mut [i16]
@@ -20,7 +20,7 @@
     unsafe { upsample_horizontal_filtered::<2, 1, 2>(input, output) }
 }
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[inline(always)]
 unsafe fn upsample_horizontal_8<const SHIFT: i32>(
     in_ptr: *const i16, out_ptr: *mut i16, v_even_bias: int16x8_t, v_odd_bias: int16x8_t
@@ -42,7 +42,7 @@
     }
 }
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[target_feature(enable = "neon")]
 unsafe fn upsample_horizontal_filtered<const SHIFT: i32, const EVEN: i16, const ODD: i16>(
     input: &[i16], output: &mut [i16]
@@ -109,7 +109,7 @@
     output[output.len() - 1] = (4 * input[len - 1] + ODD) >> SHIFT;
 }
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[target_feature(enable = "neon")]
 pub unsafe fn upsample_vertical_neon(
     input: &[i16], in_near: &[i16], in_far: &[i16], _scratch: &mut [i16], output: &mut [i16]
@@ -117,7 +117,7 @@
     unsafe { upsample_vertical_filtered::<true>(input, in_near, in_far, output) }
 }
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[inline(always)]
 unsafe fn upsample_vertical_8<const ROUND: bool>(
     in_ptr: *const i16, near_ptr: *const i16, far_ptr: *const i16, top_ptr: *mut i16,
@@ -147,7 +147,7 @@
     }
 }
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[target_feature(enable = "neon")]
 unsafe fn upsample_vertical_filtered<const ROUND: bool>(
     input: &[i16], in_near: &[i16], in_far: &[i16], output: &mut [i16]
@@ -215,7 +215,7 @@
     }
 }
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[inline(always)]
 unsafe fn upsample_hv_8(
     in_ptr: *const i16, near_ptr: *const i16, far_ptr: *const i16,
@@ -261,7 +261,7 @@
     }
 }
 
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[target_feature(enable = "neon")]
 pub unsafe fn upsample_hv_neon(
     input: &[i16], in_near: &[i16], in_far: &[i16], scratch_space: &mut [i16], output: &mut [i16]
