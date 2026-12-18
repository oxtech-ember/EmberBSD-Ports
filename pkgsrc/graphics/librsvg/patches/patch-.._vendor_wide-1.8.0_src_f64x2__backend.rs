$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/f64x2_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/f64x2_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128d;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = float64x2_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmpeq_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_eq(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(vceqq_f64(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -44,7 +44,7 @@
             Self(_mm_cmpneq_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_ne(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !Self(vreinterpretq_f64_u64(vceqq_f64(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -62,7 +62,7 @@
             Self(_mm_cmplt_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_lt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(vcltq_f64(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -82,7 +82,7 @@
             Self(_mm_cmpgt_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(vcgtq_f64(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -100,7 +100,7 @@
             Self(_mm_cmple_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(vcleq_f64(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -118,7 +118,7 @@
             Self(_mm_cmpge_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(vcgeq_f64(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -136,7 +136,7 @@
             Self(_mm_blendv_pd(if_false.0, if_true.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_true.0, if_false.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_f64(vreinterpretq_u64_f64(self.0), if_true.0, if_false.0))
           } else {
             generic_bit_blend(self, if_true, if_false)
@@ -151,7 +151,7 @@
             _mm_movemask_pd(self.0) as u32
           } else if #[cfg(target_feature="simd128")] {
             u64x2_bitmask(self.0) as u32
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             let e = vreinterpretq_u64_f64(self.0);
 
             (vgetq_lane_u64(e,0) >> 63 | ((vgetq_lane_u64(e,1) >> 62) & 0x2)) as u32
@@ -192,7 +192,7 @@
             Self(_mm_unpacklo_pd(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_shuffle::<0, 2>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vzip1q_f64(self.0, other.0))
           } else {
             Self::from_array([self.as_array()[0], other.as_array()[0]])
@@ -207,7 +207,7 @@
             Self(_mm_unpackhi_pd(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_shuffle::<1, 3>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vzip2q_f64(self.0, other.0))
           } else {
             Self::from_array([self.as_array()[1], other.as_array()[1]])
@@ -220,7 +220,7 @@
         pick! {
           if #[cfg(any(
             target_feature="sse2",
-            all(target_feature="neon",target_arch="aarch64"),
+            all(target_feature="neon",target_arch="aarch64",target_endian="little"),
             target_feature="simd128",
           ))] {
             [data[0].interleave_low(data[1]), data[0].interleave_high(data[1])]
@@ -243,7 +243,7 @@
             Self(_mm_xor_pd(self.0, Self::splat(-0.0).0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_neg(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vnegq_f64(self.0))
           } else {
             Self::from_array([
@@ -262,7 +262,7 @@
             self ^ all_bits
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_not(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u32(vmvnq_u32(vreinterpretq_u32_f64(self.0))))
           } else {
             Self::from_array([
@@ -280,7 +280,7 @@
             Self(_mm_add_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_add(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vaddq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -298,7 +298,7 @@
             Self(_mm_sub_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_sub(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsubq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -316,7 +316,7 @@
             Self(_mm_mul_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_mul(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmulq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -334,7 +334,7 @@
             Self(_mm_div_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_div(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vdivq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -360,7 +360,7 @@
             Self(_mm_and_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_and(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(vandq_u64(vreinterpretq_u64_f64(self.0), vreinterpretq_u64_f64(rhs.0))))
           } else {
             Self::from_array([
@@ -378,7 +378,7 @@
             Self(_mm_or_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_or(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(vorrq_u64(vreinterpretq_u64_f64(self.0), vreinterpretq_u64_f64(rhs.0))))
           } else {
             Self::from_array([
@@ -396,7 +396,7 @@
             Self(_mm_xor_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_xor(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_f64_u64(veorq_u64(vreinterpretq_u64_f64(self.0), vreinterpretq_u64_f64(rhs.0))))
           } else {
             Self::from_array([
@@ -416,7 +416,7 @@
           } else if #[cfg(any(target_feature="sse2", target_feature="simd128"))] {
             let a: [f64;2] = cast(self);
             a.iter().sum()
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vgetq_lane_f64(self.0,0) + vgetq_lane_f64(self.0,1)
           } else {
             self.0.arr.iter().sum()
@@ -437,7 +437,7 @@
             Self(_mm_or_pd(_mm_and_pd(if_one.0, self.0), _mm_andnot_pd(self.0, if_zero.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_one.0, if_zero.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_f64(vreinterpretq_u64_f64(self.0), if_one.0, if_zero.0))
           } else {
             generic_bit_blend(self, if_one, if_zero)
@@ -452,7 +452,7 @@
             Self(_mm_cmpunord_pd(self.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_ne(self.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !Self(vreinterpretq_f64_u64(vceqq_f64(self.0, self.0)))
           } else {
             Self::from_array([
@@ -535,7 +535,7 @@
               f64x2_pmax(self.0, rhs.0),
               f64x2_ne(self.0, self.0), // NaN check
             ))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxnmq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -553,7 +553,7 @@
             Self(_mm_max_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_pmax(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -584,7 +584,7 @@
               f64x2_pmin(self.0, rhs.0),
               f64x2_ne(self.0, self.0), // NaN check
             ))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminnmq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -602,7 +602,7 @@
             Self(_mm_min_pd(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_pmin(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_f64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -618,7 +618,7 @@
         pick! {
           if #[cfg(any(
             target_feature="simd128",
-            all(target_feature="neon",target_arch="aarch64"),
+            all(target_feature="neon",target_arch="aarch64",target_endian="little"),
           ))] {
             // `fast_clamp` already works.
             self.fast_clamp(min, max)
@@ -638,7 +638,7 @@
             Self(_mm_max_pd(min.0, _mm_min_pd(max.0, self.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_max(f64x2_min(self.0, max.0), min.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vmaxq_f64(vminq_f64(self.0, max.0), min.0))
           } else {
             // The standard library does not have NaN propagating `min` and `max`
@@ -654,7 +654,7 @@
     #[inline]
     pub(crate) fn reduce_max_backend(self) -> f64 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vmaxnmvq_f64(self.0)
           } else {
             let self_array = self.to_array();
@@ -666,7 +666,7 @@
     #[inline]
     pub(crate) fn fast_reduce_max_backend(self) -> f64 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vmaxnmvq_f64(self.0)
           } else {
             let [e0, e1] = self.to_array();
@@ -678,7 +678,7 @@
     #[inline]
     pub(crate) fn reduce_min_backend(self) -> f64 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vminnmvq_f64(self.0)
           } else {
             let self_array = self.to_array();
@@ -690,7 +690,7 @@
     #[inline]
     pub(crate) fn fast_reduce_min_backend(self) -> f64 {
         pick! {
-          if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+          if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
             vminnmvq_f64(self.0)
           } else {
             let [e0, e1] = self.to_array();
@@ -704,7 +704,7 @@
         pick! {
           if #[cfg(target_feature="simd128")] {
             Self(f64x2_abs(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vabsq_f64(self.0))
           } else {
             let non_sign_bits = f64x2::from(f64::from_bits(i64::MAX as u64));
@@ -720,7 +720,7 @@
             Self(f64x2_floor(self.0))
           } else if #[cfg(target_feature="sse4.1")] {
             Self(_mm_floor_pd(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vrndmq_f64(self.0))
           } else if #[cfg(feature="std")] {
             let base: [f64; 2] = cast(self);
@@ -743,7 +743,7 @@
             Self(f64x2_ceil(self.0))
           } else if #[cfg(target_feature="sse4.1")] {
             Self(_mm_ceil_pd(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vrndpq_f64(self.0))
           } else if #[cfg(feature="std")] {
             let base: [f64; 2] = cast(self);
@@ -796,7 +796,7 @@
 
             // `abs` keeps the original sign.
             bounds_mask.abs().bitselect(result_abs, self)
-          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
             Self(vrndaq_f64(self.0))
           } else {
             const_f64_as_f64x2!(HALF_NEXT_DOWN, 0.5_f64.next_down());
@@ -833,7 +833,7 @@
 
             let cast: i64x2 = cast(_mm_cvtpd_epi64(non_nan.0));
             flip_to_max ^ cast
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             cast(Self(vreinterpretq_f64_s64(vcvtnq_s64_f64(self.0))))
           } else {
             let rounded: [f64; 2] = cast(self.round_ties_even());
@@ -860,7 +860,7 @@
             Self(_mm_round_pd::<{_MM_FROUND_NO_EXC | _MM_FROUND_TO_NEAREST_INT}>(self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_nearest(self.0))
-          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
             Self(vrndnq_f64(self.0))
           } else {
             const SIGN_MASK: f64x2 = f64x2::splat(-0.0);
@@ -883,7 +883,7 @@
             Self(_mm_round_pd::<{_MM_FROUND_NO_EXC | _MM_FROUND_TO_ZERO}>(self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_trunc(self.0))
-          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
             Self(vrndq_f64(self.0))
           } else {
             // There does not seem to be an SSE2 intrinsic for this.
@@ -918,7 +918,7 @@
 
             let cast: i64x2 = cast(_mm_cvttpd_epi64(non_nan.0));
             flip_to_max ^ cast
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             cast(Self(vreinterpretq_f64_s64(vcvtq_s64_f64(self.0))))
           } else {
             // There does not seem to be an intrinsic for `wasm32`.
@@ -944,7 +944,7 @@
         pick! {
           if #[cfg(all(target_feature="fma"))] {
             Self(_mm_fmadd_pd(self.0, a.0, b.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vfmaq_f64(b.0, self.0, a.0))
           } else {
             (self * a) + b
@@ -957,7 +957,7 @@
         pick! {
           if #[cfg(all(target_feature="fma"))] {
             Self(_mm_fmsub_pd(self.0, a.0, b.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vfmaq_f64(vnegq_f64(b.0), self.0, a.0))
           } else {
             (self * a) - b
@@ -970,7 +970,7 @@
         pick! {
             if #[cfg(all(target_feature="fma"))] {
               Self(_mm_fnmadd_pd(self.0, a.0, b.0))
-            } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+            } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
               Self(vfmsq_f64(b.0, self.0, a.0))
             } else {
               b - (self * a)
@@ -983,7 +983,7 @@
         pick! {
             if #[cfg(all(target_feature="fma"))] {
               Self(_mm_fnmsub_pd(self.0, a.0, b.0))
-            } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+            } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
               Self(vnegq_f64(vfmaq_f64(b.0, self.0, a.0)))
             } else {
               -(self * a) - b
@@ -1116,7 +1116,7 @@
             Self(_mm_sqrt_pd(self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_sqrt(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsqrtq_f64(self.0))
           } else if #[cfg(feature="std")] {
             Self::from_array([
@@ -2041,7 +2041,7 @@
             Self(_mm_cvtepi32_pd(v.0) )
           } else if #[cfg(target_feature="simd128")] {
             Self(f64x2_convert_low_i32x4(v.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vcvtq_f64_s64(vmovl_s32(vget_low_s32(v.0))))
           } else {
             Self::from_array([
