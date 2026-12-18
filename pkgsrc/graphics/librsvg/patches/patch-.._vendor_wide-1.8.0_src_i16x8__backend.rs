$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/i16x8_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/i16x8_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = int16x8_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmplt_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_lt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s16_u16(vcltq_s16(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -50,7 +50,7 @@
             Self(_mm_cmpgt_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s16_u16(vcgtq_s16(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -74,7 +74,7 @@
             !self.simd_gt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_gt(rhs)
           } else {
             Self::from_array([
@@ -98,7 +98,7 @@
             !self.simd_lt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_lt(rhs)
           } else {
             Self::from_array([
@@ -127,7 +127,7 @@
             // Mask `rhs` to 15 to match `wrapping_shr`.
             let rhs = _mm_and_si128(rhs.0, _mm_set1_epi16(15));
             cast(_mm_srav_epi16(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             // Mask `rhs` to 15 to match `wrapping_shr`, and negate it because
             // there is no shift-right intrinsic.
             let neg_rhs = vnegq_s16(vreinterpretq_s16_u16(vandq_u16(rhs.0, vmovq_n_u16(15))));
@@ -159,7 +159,7 @@
             Self(_mm_sra_epi16(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_shr(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 16` to perform wrapping shift and not unbounded shift.
             Self(vshlq_s16(self.0, vmovq_n_s16( -(rhs as i16 & 15))))
           } else {
@@ -184,7 +184,7 @@
             Self(_mm_max_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_max(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_s16(self.0, rhs.0))
           } else {
             self.simd_lt(rhs).select(rhs, self)
@@ -199,7 +199,7 @@
             Self(_mm_min_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_min(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_s16(self.0, rhs.0))
           } else {
             self.simd_lt(rhs).select(self, rhs)
@@ -218,7 +218,7 @@
               let lo16 = _mm_srli_epi32::<16>(sum32);
               let sum16 = _mm_max_epi16(sum32, lo16);
               _mm_extract_epi16::<0>(sum16) as i16
-            } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+            } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
               vmaxvq_s16(self.0)
             } else {
             let arr: [i16; 8] = cast(self);
@@ -247,7 +247,7 @@
               let lo16 = _mm_srli_epi32::<16>(sum32);
               let sum16 = _mm_min_epi16(sum32, lo16);
               _mm_extract_epi16::<0>(sum16) as i16
-            } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+            } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
               vminvq_s16(self.0)
             } else {
             let arr: [i16; 8] = cast(self);
@@ -270,7 +270,7 @@
         pick! {
           if #[cfg(all(target_feature="avx512bw", target_feature="avx512vl"))] {
             cast(_mm_srav_epi16(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_s16(self.0, vnegq_s16(vreinterpretq_s16_u16(rhs.min(u16x8::splat(16)).0))))
@@ -299,7 +299,7 @@
             Self(_mm_sra_epi16(self.0, cast([rhs as u64, 0])))
           } else if #[cfg(target_feature="simd128")] {
             if rhs < 16 { Self(i16x8_shr(self.0, rhs)) } else { self.is_negative() }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_s16(self.0, vmovq_n_s16(-rhs.min(16).cast_signed() as i16)))
@@ -325,7 +325,7 @@
             Self(_mm_adds_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_add_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_s16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -349,7 +349,7 @@
             Self(_mm_subs_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_sub_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_s16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -389,7 +389,7 @@
               lo: i32x4(_mm_unpacklo_epi16(low, high)),
               hi: i32x4(_mm_unpackhi_epi16(low, high))
             })
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let lhs_low = vget_low_s16(self.0);
             let rhs_low = vget_low_s16(rhs.0);
 
@@ -428,7 +428,7 @@
               u16x8(i16x8_shuffle::<0, 2, 4, 6, 8, 10, 12, 14>(low_wide_mul, high_wide_mul)),
               i16x8(i16x8_shuffle::<1, 3, 5, 7, 9, 11, 13, 15>(low_wide_mul, high_wide_mul)),
             )
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_s16_s32(
               vmull_s16(vget_low_s16(self.0), vget_low_s16(rhs.0)),
             );
@@ -489,7 +489,7 @@
         pick! {
           if #[cfg(target_feature="sse2")] {
             Self(_mm_mulhi_epi16(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let lhs_low = vget_low_s16(self.0);
             let rhs_low = vget_low_s16(rhs.0);
 
@@ -538,7 +538,7 @@
             Self(_mm_xor_si128(_mm_add_epi16(self.0, mask), mask))
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_abs(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vabsq_s16(self.0))
           } else {
             let arr: [i16; 8] = cast(self);
@@ -560,7 +560,7 @@
     #[inline]
     pub(crate) fn is_positive_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s16_u16(vcgtzq_s16(self.0)))
           } else {
             self.simd_gt(Self::ZERO)
@@ -571,7 +571,7 @@
     #[inline]
     pub(crate) fn is_negative_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s16_u16(vcltzq_s16(self.0)))
           } else if #[cfg(target_feature = "sse2")] {
             Self(_mm_srai_epi16::<15>(self.0))
@@ -588,7 +588,7 @@
                 Self(_mm_subs_epi16(_mm_setzero_si128(), self.0))
             } else if #[cfg(target_feature="simd128")] {
                 Self(i16x8_sub_sat(Self::ZERO.0, self.0))
-            } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+            } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
                 Self(vqnegq_s16(self.0))
             } else {
                 // Efficient computation of
@@ -601,7 +601,7 @@
     #[inline]
     pub(crate) fn saturating_abs_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vqabsq_s16(self.0))
             } else {
                 // If `self == MIN`, flip all bits to change the result from
@@ -614,7 +614,7 @@
     #[inline]
     pub(crate) fn saturating_add_unsigned_backend(self, rhs: u16x8) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vuqaddq_s16(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_unsigned(rhs);
@@ -679,7 +679,7 @@
             i16x8(_mm_packs_epi32( v.0.lo.0, v.0.hi.0 ))
           } else if #[cfg(target_feature="simd128")] {
             i16x8(i16x8_narrow_i32x4(v.0.lo.0, v.0.hi.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             i16x8(vcombine_s16(vqmovn_s32(v.0.lo.0), vqmovn_s32(v.0.hi.0)))
           } else {
             fn clamp(a : i32) -> i16 {
@@ -742,7 +742,7 @@
             unsafe { Self(_mm_loadu_si128(input.as_ptr() as *const __m128i)) }
           } else if #[cfg(target_feature="simd128")] {
             unsafe { Self(v128_load(input.as_ptr() as *const v128 )) }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             unsafe { Self(vld1q_s16( input.as_ptr() as *const i16 )) }
           } else {
             // 2018 edition doesn't have try_into
@@ -758,7 +758,7 @@
             i32x4(_mm_madd_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             i32x4(i32x4_dot_i16x8(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             let pl = vmull_s16(vget_low_s16(self.0),  vget_low_s16(rhs.0));
             let ph = vmull_high_s16(self.0, rhs.0);
             i32x4(vpaddq_s32(pl, ph))
@@ -791,7 +791,7 @@
             Self(s)
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_q15mulr_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqrdmulhq_s16(self.0, rhs.0))
           } else {
             // compiler does a surprisingly good job of vectorizing this
@@ -828,7 +828,7 @@
             Self(s)
           } else if #[cfg(target_feature="simd128")] {
             Self(i16x8_q15mulr_sat(self.0, i16x8_splat(rhs)))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqrdmulhq_n_s16(self.0, rhs))
           } else {
             // compiler does a surprisingly good job of vectorizing this
