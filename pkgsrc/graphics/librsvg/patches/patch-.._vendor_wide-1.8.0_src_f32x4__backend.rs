$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/f32x4_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/f32x4_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
     pub(crate) type Inner = float32x4_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmpeq_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_eq(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vceqq_f32(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -46,7 +46,7 @@
             Self(_mm_cmpneq_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_ne(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vmvnq_u32(vceqq_f32(self.0, rhs.0))))
           } else {
             Self::from_array([
@@ -66,7 +66,7 @@
             Self(_mm_cmplt_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_lt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vcltq_f32(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -86,7 +86,7 @@
             Self(_mm_cmpgt_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vcgtq_f32(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -106,7 +106,7 @@
             Self(_mm_cmple_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vcleq_f32(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -126,7 +126,7 @@
             Self(_mm_cmpge_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vcgeq_f32(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -146,7 +146,7 @@
             Self(_mm_blendv_ps(if_false.0, if_true.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_true.0, if_false.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_f32(vreinterpretq_u32_f32(self.0), if_true.0, if_false.0))
           } else {
             generic_bit_blend(self, if_true, if_false)
@@ -161,7 +161,7 @@
             _mm_movemask_ps(self.0) as u32
           } else if #[cfg(target_feature="simd128")] {
             u32x4_bitmask(self.0) as u32
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // set all to 1 if top bit is set, else 0
             let masked = vcltq_s32( vreinterpretq_s32_f32(self.0), vdupq_n_s32(0));
 
@@ -210,7 +210,7 @@
             Self(_mm_unpacklo_ps(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_shuffle::<0, 4, 1, 5>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))]{
             Self(vzip1q_f32(self.0, other.0))
           } else {
             Self::from_array([
@@ -230,7 +230,7 @@
             Self(_mm_unpackhi_ps(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_shuffle::<2, 6, 3, 7>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vzip2q_f32(self.0, other.0))
           } else {
             Self::from_array([
@@ -255,7 +255,7 @@
             _MM_TRANSPOSE4_PS(&mut e0.0, &mut e1.0, &mut e2.0, &mut e3.0);
 
             [e0, e1, e2, e3]
-          } else if #[cfg(any(all(target_feature="neon",target_arch="aarch64"), target_feature="simd128"))] {
+          } else if #[cfg(any(all(target_feature="neon",target_arch="aarch64",target_endian="little"), target_feature="simd128"))] {
             let a = data[0].interleave_low(data[2]);
             let b = data[1].interleave_low(data[3]);
             let c = data[0].interleave_high(data[2]);
@@ -300,7 +300,7 @@
             Self(_mm_xor_ps(self.0, Self::splat(-0.0).0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_neg(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vnegq_f32(self.0))
           } else {
             Self::from_array([
@@ -325,7 +325,7 @@
             Self(_mm_add_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_add(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vaddq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -345,7 +345,7 @@
             Self(_mm_sub_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_sub(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsubq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -365,7 +365,7 @@
             Self(_mm_mul_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_mul(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmulq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -385,7 +385,7 @@
             Self(_mm_div_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_div(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vdivq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -415,7 +415,7 @@
             Self(_mm_and_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_and(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vandq_u32(vreinterpretq_u32_f32(self.0), vreinterpretq_u32_f32(rhs.0))))
           } else {
             Self::from_array([
@@ -435,7 +435,7 @@
             Self(_mm_or_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_or(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vorrq_u32(vreinterpretq_u32_f32(self.0), vreinterpretq_u32_f32(rhs.0))))
           } else {
             Self::from_array([
@@ -455,7 +455,7 @@
             Self(_mm_xor_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_xor(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(veorq_u32(vreinterpretq_u32_f32(self.0), vreinterpretq_u32_f32(rhs.0))))
           } else {
             Self::from_array([
@@ -487,7 +487,7 @@
             Self(_mm_or_ps(_mm_and_ps(if_one.0, self.0), _mm_andnot_ps(self.0, if_zero.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_one.0, if_zero.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_f32(vreinterpretq_u32_f32(self.0), if_one.0, if_zero.0))
           } else {
             generic_bit_blend(self, if_one, if_zero)
@@ -502,7 +502,7 @@
             Self(_mm_cmpunord_ps(self.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_ne(self.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f32_u32(vmvnq_u32(vceqq_f32(self.0, self.0))))
           } else {
             Self::from_array([
@@ -550,7 +550,7 @@
             Self(_mm_rcp_ps(self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_div(f32x4_splat(1.0), self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vdivq_f32(vdupq_n_f32(1.0), self.0))
           } else {
             Self::from_array([
@@ -570,7 +570,7 @@
             Self(_mm_rsqrt_ps(self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_div(f32x4_splat(1.0), f32x4_sqrt(self.0)))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vdivq_f32(vdupq_n_f32(1.0), vsqrtq_f32(self.0)))
           } else if #[cfg(feature="std")] {
             Self::from_array([
@@ -610,7 +610,7 @@
               f32x4_pmax(self.0, rhs.0),
               f32x4_ne(self.0, self.0), // NaN check
             ))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxnmq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -630,7 +630,7 @@
             Self(_mm_max_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_pmax(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -663,7 +663,7 @@
               f32x4_pmin(self.0, rhs.0),
               f32x4_ne(self.0, self.0), // NaN check
             ))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminnmq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -683,7 +683,7 @@
             Self(_mm_min_ps(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_pmin(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_f32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -701,7 +701,7 @@
         pick! {
           if #[cfg(any(
             target_feature="simd128",
-            all(target_feature="neon",target_arch="aarch64"),
+            all(target_feature="neon",target_arch="aarch64",target_endian="little"),
           ))] {
             // `fast_clamp` already works.
             self.fast_clamp(min, max)
@@ -721,7 +721,7 @@
             Self(_mm_max_ps(min.0, _mm_min_ps(max.0, self.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_max(f32x4_min(self.0, max.0), min.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vmaxq_f32(vminq_f32(self.0, max.0), min.0))
           } else {
             // The standard library does not have NaN propagating `min` and `max`
@@ -737,7 +737,7 @@
     #[inline]
     pub(crate) fn reduce_max_backend(self) -> f32 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vmaxnmvq_f32(self.0)
           } else if #[cfg(any(target_feature = "sse2", target_feature = "simd128"))] {
             let reduce_2 = self.max(self.shuffle_consts::<2, 3, 0, 1>());
@@ -753,7 +753,7 @@
     #[inline]
     pub(crate) fn fast_reduce_max_backend(self) -> f32 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vmaxnmvq_f32(self.0)
           } else if #[cfg(any(target_feature = "sse2", target_feature = "simd128"))] {
             let reduce_2 = self.fast_max(self.shuffle_consts::<2, 3, 0, 1>());
@@ -769,7 +769,7 @@
     #[inline]
     pub(crate) fn reduce_min_backend(self) -> f32 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vminnmvq_f32(self.0)
           } else if #[cfg(any(target_feature = "sse2", target_feature = "simd128"))] {
             let reduce_2 = self.min(self.shuffle_consts::<2, 3, 0, 1>());
@@ -785,7 +785,7 @@
     #[inline]
     pub(crate) fn fast_reduce_min_backend(self) -> f32 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vminnmvq_f32(self.0)
           } else if #[cfg(any(target_feature = "sse2", target_feature = "simd128"))] {
             let reduce_2 = self.fast_min(self.shuffle_consts::<2, 3, 0, 1>());
@@ -803,7 +803,7 @@
         pick! {
           if #[cfg(target_feature="simd128")] {
             Self(f32x4_abs(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vabsq_f32(self.0))
           } else {
             let non_sign_bits = f32x4::from(f32::from_bits(i32::MAX as u32));
@@ -819,7 +819,7 @@
             Self(f32x4_floor(self.0))
           } else if #[cfg(target_feature="sse4.1")] {
             Self(_mm_floor_ps(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vrndmq_f32(self.0))
           } else if #[cfg(target_feature = "sse2")] {
             // Based on https://github.com/bitshifter/glam-rs/blob/main/src/sse2.rs `m128_floor`
@@ -865,7 +865,7 @@
             Self(f32x4_ceil(self.0))
           } else if #[cfg(target_feature="sse4.1")] {
             Self(_mm_ceil_ps(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vrndpq_f32(self.0))
           } else if #[cfg(target_feature = "sse2")] {
             // Based on https://github.com/bitshifter/glam-rs/blob/main/src/sse2.rs `m128_ceil`
@@ -960,7 +960,7 @@
 
             // `abs` keeps the original sign.
             bounds_mask.abs().bitselect(result_abs, self)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vrndaq_f32(self.0))
           } else {
             const_f32_as_f32x4!(HALF_NEXT_DOWN, 0.5_f32.next_down());
@@ -1000,7 +1000,7 @@
             flip_to_max ^ cast
           } else if #[cfg(target_feature="simd128")] {
             cast(Self(i32x4_trunc_sat_f32x4(f32x4_nearest(self.0))))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             cast(Self(vreinterpretq_f32_s32(vcvtnq_s32_f32(self.0))))
           } else {
             let rounded: [f32; 4] = cast(self.round());
@@ -1038,7 +1038,7 @@
             mask.select(self, f)
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_nearest(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vrndnq_f32(self.0))
           } else {
             // Note(Lokathor): This software fallback is probably very slow compared
@@ -1091,7 +1091,7 @@
             bounds_mask.abs().select(result, self)
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_trunc(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vrndq_f32(self.0))
           } else {
             let array: [f32; 4] = cast(self);
@@ -1124,7 +1124,7 @@
             flip_to_max ^ cast
           } else if #[cfg(target_feature="simd128")] {
             cast(Self(i32x4_trunc_sat_f32x4(self.0)))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             cast(Self(vreinterpretq_f32_s32(vcvtq_s32_f32(self.0))))
           } else {
             let n: [f32;4] = cast(self);
@@ -1154,7 +1154,7 @@
         pick! {
           if #[cfg(all(target_feature="sse2",target_feature="fma"))] {
             Self(_mm_fmadd_ps(self.0, a.0, b.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vfmaq_f32(b.0, self.0, a.0))
           } else {
             (self * a) + b
@@ -1167,7 +1167,7 @@
         pick! {
           if #[cfg(all(target_feature="sse2",target_feature="fma"))] {
             Self(_mm_fmsub_ps(self.0, a.0, b.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vfmaq_f32(vnegq_f32(b.0), self.0, a.0))
           } else {
             (self * a) - b
@@ -1180,7 +1180,7 @@
         pick! {
           if #[cfg(all(target_feature="sse2",target_feature="fma"))] {
             Self(_mm_fnmadd_ps(self.0, a.0, b.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vfmsq_f32(b.0, self.0, a.0))
           } else {
             b - (self * a)
@@ -1193,7 +1193,7 @@
         pick! {
           if #[cfg(all(target_feature="sse2",target_feature="fma"))] {
             Self(_mm_fnmsub_ps(self.0, a.0, b.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vnegq_f32(vfmaq_f32(b.0, self.0, a.0)))
           } else {
             -(self * a) - b
@@ -1322,7 +1322,7 @@
             Self(_mm_sqrt_ps(self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_sqrt(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsqrtq_f32(self.0))
           } else if #[cfg(feature="std")] {
             Self::from_array([
@@ -2016,7 +2016,7 @@
             Self(_mm_cvtepi32_ps(v.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f32x4_convert_i32x4(v.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vcvtq_f32_s32(v.0))
           } else {
             Self::from_array([
