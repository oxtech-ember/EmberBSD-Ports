$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/i8x16_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/i8x16_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = int8x16_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmplt_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_lt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s8_u8(vcltq_s8(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -58,7 +58,7 @@
             Self(_mm_cmpgt_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s8_u8(vcgtq_s8(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -90,7 +90,7 @@
             !self.simd_gt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_gt(rhs)
           } else {
             Self::from_array([
@@ -122,7 +122,7 @@
             !self.simd_lt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_lt(rhs)
           } else {
             Self::from_array([
@@ -158,7 +158,7 @@
         // to `i16` or `i32` then converting back after multiplication, but that may
         // not actually be faster than auto-vectorization.
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // Mask `rhs` to 7 to match `wrapping_shr`, and negate it because
             // there is no shift-right intrinsic.
             let neg_rhs = vnegq_s8(vreinterpretq_s8_u8(vandq_u8(rhs.0, vmovq_n_u8(7))));
@@ -198,7 +198,7 @@
           if #[cfg(target_feature="simd128")] {
             // Mask `rhs` to 7 to match `wrapping_shr`.
             Self(i8x16_shr(self.0, rhs & 7))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Mask `rhs` to 7 to match `wrapping_shr`, and negate it because
             // there is no shift-right intrinsic.
             Self(vshlq_s8(self.0, vmovq_n_s8(-(rhs as i8 & 7))))
@@ -234,7 +234,7 @@
             Self(_mm_max_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_max(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_s8(self.0, rhs.0))
           } else {
             self.simd_lt(rhs).select(rhs, self)
@@ -249,7 +249,7 @@
             Self(_mm_min_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_min(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_s8(self.0, rhs.0))
           } else {
             self.simd_lt(rhs).select(self, rhs)
@@ -293,7 +293,7 @@
             let rhs = i8x16_shuffle::<1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0>(max, max);
             let max = i8x16_max(max, rhs);
             i8x16_extract_lane::<0>(max)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             let rhs = vqtbl1q_s8(self.0, SHUFFLE_1.0);
             let max = vmaxq_s8(self.0, rhs);
             let rhs = vqtbl1q_s8(max, SHUFFLE_2.0);
@@ -346,7 +346,7 @@
             let rhs = i8x16_shuffle::<1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0>(min, min);
             let min = i8x16_min(min, rhs);
             i8x16_extract_lane::<0>(min)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             let rhs = vqtbl1q_s8(self.0, SHUFFLE_1.0);
             let min = vminq_s8(self.0, rhs);
             let rhs = vqtbl1q_s8(min, SHUFFLE_2.0);
@@ -369,7 +369,7 @@
         // to `i16` or `i32` then converting back after multiplication, but that may
         // not actually be faster than auto-vectorization.
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             let neg_rhs = vnegq_s8(vreinterpretq_s8_u8(rhs.min(u8x16::splat(8)).0));
@@ -408,7 +408,7 @@
         pick! {
           if #[cfg(target_feature="simd128")] {
             if rhs < 8 { Self(i8x16_shr(self.0, rhs)) } else { self.is_negative() }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_s8(self.0, vmovq_n_s8(-rhs.min(8).cast_signed() as i8)))
@@ -444,7 +444,7 @@
             Self(_mm_adds_epi8(self.0, rhs.0) )
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_add_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_s8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -476,7 +476,7 @@
             Self(_mm_subs_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_sub_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_s8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -513,7 +513,7 @@
     #[inline]
     pub(crate) fn widening_mul_backend(self, rhs: Self) -> i16x16 {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vmull_s8(vget_low_s8(self.0), vget_low_s8(rhs.0));
             let high_wide_mul = vmull_s8(vget_high_s8(self.0), vget_high_s8(rhs.0));
 
@@ -550,7 +550,7 @@
     #[inline]
     pub(crate) fn mul_keep_low_high_backend(self, rhs: Self) -> (u8x16, i8x16) {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_s8_s16(
               vmull_s8(vget_low_s8(self.0), vget_low_s8(rhs.0)),
             );
@@ -634,7 +634,7 @@
     #[inline]
     pub(crate) fn mul_keep_high_backend(self, rhs: Self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_s8_s16(
               vmull_s8(vget_low_s8(self.0), vget_low_s8(rhs.0)),
             );
@@ -685,7 +685,7 @@
             (self ^ is_negative) - is_negative
           } else if #[cfg(target_feature="simd128")] {
             Self(i8x16_abs(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vabsq_s8(self.0))
           } else {
             let arr: [i8; 16] = cast(self);
@@ -714,7 +714,7 @@
     #[inline]
     pub(crate) fn is_positive_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s8_u8(vcgtzq_s8(self.0)))
           } else {
             self.simd_gt(Self::ZERO)
@@ -725,7 +725,7 @@
     #[inline]
     pub(crate) fn is_negative_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s8_u8(vcltzq_s8(self.0)))
           } else {
             self.simd_lt(Self::ZERO)
@@ -740,7 +740,7 @@
                 Self(_mm_subs_epi8(_mm_setzero_si128(), self.0))
             } else if #[cfg(target_feature="simd128")] {
                 Self(i8x16_sub_sat(Self::ZERO.0, self.0))
-            } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+            } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
                 Self(vqnegq_s8(self.0))
             } else {
                 // Efficient computation of
@@ -753,7 +753,7 @@
     #[inline]
     pub(crate) fn saturating_abs_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vqabsq_s8(self.0))
             } else {
                 // If `self == MIN`, flip all bits to change the result from
@@ -766,7 +766,7 @@
     #[inline]
     pub(crate) fn saturating_add_unsigned_backend(self, rhs: u8x16) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vuqaddq_s8(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_unsigned(rhs);
@@ -787,7 +787,7 @@
             i8x16(_mm_packs_epi16( _mm256_extractf128_si256::<0>(v.0), _mm256_extractf128_si256::<1>(v.0)))
           } else if #[cfg(target_feature="sse2")] {
             i8x16(_mm_packs_epi16( v.0.lo.0, v.0.hi.0 ))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             i8x16(vcombine_s8(vqmovn_s16(v.0.lo.0), vqmovn_s16(v.0.hi.0)))
           } else if #[cfg(target_feature="simd128")] {
             i8x16(i8x16_narrow_i16x8(v.0.lo.0, v.0.hi.0))
@@ -867,7 +867,7 @@
             Self(unsafe { _mm_loadu_si128(input.as_ptr() as *const __m128i) })
           } else if #[cfg(target_feature="simd128")] {
             Self(unsafe { v128_load(input.as_ptr() as *const v128) })
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(unsafe { vld1q_s8(input.as_ptr() as *const i8) })
           } else {
             // 2018 edition doesn't have try_into
