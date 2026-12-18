$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/u8x16_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/u8x16_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = uint8x16_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmpeq_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_eq(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vceqq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -58,7 +58,7 @@
             !self.simd_eq(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_ne(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_eq(rhs)
           } else {
             Self::from_array([
@@ -94,7 +94,7 @@
             Self(_mm_cmplt_epi8(self_i8, rhs_i8))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_lt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vcltq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -130,7 +130,7 @@
             Self(_mm_cmpgt_epi8(self_i8, rhs_i8))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vcgtq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -168,7 +168,7 @@
             gt_mask ^ u8x16::splat(0xFF)
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vcleq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -206,7 +206,7 @@
             lt_mask ^ u8x16::splat(0xFF)
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vcgeq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -238,7 +238,7 @@
             Self(_mm_blendv_epi8(if_false.0, if_true.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_true.0, if_false.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u8(self.0, if_true.0, if_false.0))
           } else {
             generic_bit_blend(self, if_true, if_false)
@@ -253,7 +253,7 @@
             _mm_movemask_epi8(self.0) as u32
           } else if #[cfg(target_feature="simd128")] {
             u8x16_bitmask(self.0) as u32
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // set all to 1 if top bit is set, else 0
             let masked = vcltzq_s8(self.cast_signed().0);
 
@@ -299,7 +299,7 @@
             _mm_movemask_epi8(self.0) != 0
           } else if #[cfg(target_feature="simd128")] {
             u8x16_bitmask(self.0) != 0
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             vminvq_s8(self.cast_signed().0) < 0
           } else {
             let v : [u64;2] = cast(self);
@@ -315,7 +315,7 @@
             _mm_movemask_epi8(self.0) == 0b1111_1111_1111_1111
           } else if #[cfg(target_feature="simd128")] {
             u8x16_bitmask(self.0) == 0b1111_1111_1111_1111
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             vmaxvq_s8(self.cast_signed().0) < 0
           } else {
             let v : [u64;2] = cast(self);
@@ -331,7 +331,7 @@
                 u8x16(_mm_unpacklo_epi8(self.0, other.0))
             } else if #[cfg(target_feature = "simd128")] {
               u8x16(u8x16_shuffle::<0, 16, 1, 17, 2, 18, 3, 19, 4, 20, 5, 21, 6, 22, 7, 23>(self.0, other.0))
-            } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 let lhs = vget_low_u8(self.0);
                 let rhs = vget_low_u8(other.0);
 
@@ -359,7 +359,7 @@
                 u8x16(_mm_unpackhi_epi8(self.0, other.0))
             } else if #[cfg(target_feature = "simd128")] {
                 u8x16(u8x16_shuffle::<8, 24, 9, 25, 10, 26, 11, 27, 12, 28, 13, 29, 14, 30, 15, 31>(self.0, other.0))
-            } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 let lhs = vget_high_u8(self.0);
                 let rhs = vget_high_u8(other.0);
 
@@ -389,7 +389,7 @@
             Self(u8x16_relaxed_swizzle(self.0, indices.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_swizzle(self.0, indices.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vqtbl1q_u8(self.0, indices.0))
           } else {
             let self_array = self.to_array();
@@ -441,7 +441,7 @@
         pick! {
           if #[cfg(all(target_feature = "avx512vbmi", target_feature = "avx512vl"))] {
             u8x16(_mm_permutex2var_epi8(inputs[0].0, indices.0, inputs[1].0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let table = uint8x16x2_t(inputs[0].0, inputs[1].0);
             u8x16(vqtbl2q_u8(table, indices.0))
           } else {
@@ -476,7 +476,7 @@
     #[inline]
     pub(crate) fn shuffle_3_backend(inputs: [Self; 3], indices: u8x16) -> u8x16 {
         pick! {
-          if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let table = uint8x16x3_t(inputs[0].0, inputs[1].0, inputs[2].0);
             u8x16(vqtbl3q_u8(table, indices.0))
           } else {
@@ -498,7 +498,7 @@
     #[inline]
     pub(crate) fn shuffle_4_backend(inputs: [Self; 4], indices: u8x16) -> u8x16 {
         pick! {
-          if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let table = uint8x16x4_t(inputs[0].0, inputs[1].0, inputs[2].0, inputs[3].0);
             u8x16(vqtbl4q_u8(table, indices.0))
           } else {
@@ -673,7 +673,7 @@
     #[inline]
     pub(crate) fn neg_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+            if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
                 Self(vreinterpretq_u8_s8(vnegq_s8(vreinterpretq_s8_u8(self.0))))
             } else {
                 Self::default() - self
@@ -693,7 +693,7 @@
             Self(_mm_add_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_add(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vaddq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -725,7 +725,7 @@
             Self(_mm_sub_epi8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_sub(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsubq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -756,7 +756,7 @@
         // to `i16` then converting back after multiplication, but that may not
         // actually be faster than auto-vectorization.
         pick! {
-          if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmulq_u8(self.0, rhs.0))
           } else {
             let self_array: [u8; 16] = cast(self);
@@ -791,7 +791,7 @@
             Self(_mm_and_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_and(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vandq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -823,7 +823,7 @@
             Self(_mm_or_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_or(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vorrq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -855,7 +855,7 @@
             Self(_mm_xor_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_xor(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(veorq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -916,7 +916,7 @@
             let rhs = u8x16_shuffle::<1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0>(sum, sum);
             let sum = u8x16_add(sum, rhs);
             u8x16_extract_lane::<0>(sum)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             let rhs = vqtbl1q_u8(self.0, SHUFFLE_1.0);
             let sum = vaddq_u8(self.0, rhs);
             let rhs = vqtbl1q_u8(sum, SHUFFLE_2.0);
@@ -936,7 +936,7 @@
     #[inline]
     pub(crate) fn reduce_mul_backend(self) -> u8 {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             const HIGH_64: u8x16
               = u8x16::from_array([8, 9, 10, 11, 12, 13, 14, 15, 0, 0, 0, 0, 0, 0, 0, 0]);
             const HIGH_32: u8x16
@@ -968,7 +968,7 @@
             Self(_mm_or_si128(_mm_and_si128(if_one.0, self.0), _mm_andnot_si128(self.0, if_zero.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_one.0, if_zero.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u8(self.0, if_one.0, if_zero.0))
           } else {
             generic_bit_blend(self, if_one, if_zero)
@@ -982,7 +982,7 @@
         // to `u16` or `u32` then converting back after multiplication, but that may
         // not actually be faster than auto-vectorization.
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // Mask `rhs` to 7 to match `wrapping_shl`.
             let shift_by = vreinterpretq_s8_u8(vandq_u8(rhs.0, vmovq_n_u8(7)));
             Self(vshlq_u8(self.0, shift_by))
@@ -1021,7 +1021,7 @@
           if #[cfg(target_feature="simd128")] {
             // Mask `rhs` to 7 to match `wrapping_shl`.
             Self(u8x16_shl(self.0, rhs & 7))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Mask `rhs` to 7 to match `wrapping_shl`.
             Self(vshlq_u8(self.0, vmovq_n_s8(rhs as i8 & 7)))
           } else {
@@ -1040,7 +1040,7 @@
         // to `u16` or `u32` then converting back after multiplication, but that may
         // not actually be faster than auto-vectorization.
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // Mask `rhs` to 7 to match `wrapping_shr`, and negate it because
             // there is no shift-right intrinsic.
             let neg_rhs = vnegq_s8(vreinterpretq_s8_u8(vandq_u8(rhs.0, vmovq_n_u8(7))));
@@ -1080,7 +1080,7 @@
           if #[cfg(target_feature="simd128")] {
             // Mask `rhs` to 7 to match `wrapping_shr`.
             Self(u8x16_shr(self.0, rhs & 7))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Mask `rhs` to 7 to match `wrapping_shr`, and negate it because
             // there is no shift-right intrinsic.
             Self(vshlq_u8(self.0, vmovq_n_s8(-(rhs as i8 & 7))))
@@ -1101,7 +1101,7 @@
             Self(_mm_max_epu8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_max(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -1133,7 +1133,7 @@
             Self(_mm_min_epu8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_min(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -1194,7 +1194,7 @@
             let rhs = u8x16_shuffle::<1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0>(max, max);
             let max = u8x16_max(max, rhs);
             u8x16_extract_lane::<0>(max)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             let rhs = vqtbl1q_u8(self.0, SHUFFLE_1.0);
             let max = vmaxq_u8(self.0, rhs);
             let rhs = vqtbl1q_u8(max, SHUFFLE_2.0);
@@ -1247,7 +1247,7 @@
             let rhs = u8x16_shuffle::<1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0>(min, min);
             let min = u8x16_min(min, rhs);
             u8x16_extract_lane::<0>(min)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             let rhs = vqtbl1q_u8(self.0, SHUFFLE_1.0);
             let min = vminq_u8(self.0, rhs);
             let rhs = vqtbl1q_u8(min, SHUFFLE_2.0);
@@ -1270,7 +1270,7 @@
         // or `u32` then converting back after multiplication, but that may not
         // actually be faster than auto-vectorization.
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vshlq_u8(self.0, vreinterpretq_s8_u8(rhs.0))) & rhs.simd_lt(8)
           } else {
             let self_array = self.to_array();
@@ -1307,7 +1307,7 @@
           if #[cfg(target_feature="simd128")] {
             // The intrinsic performs wrapping shift so we need to mask the result.
             if rhs >= 8 { Self::ZERO } else { Self(u8x16_shl(self.0, rhs)) }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // The intrinsic has different semantics so we need to saturate `rhs`.
             Self(vshlq_u8(self.0, vmovq_n_s8(rhs.min(i8::MAX as u32) as i8)))
           } else {
@@ -1325,7 +1325,7 @@
         // to `u16` or `u32` then converting back after multiplication, but that may
         // not actually be faster than auto-vectorization.
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // mask to hide `rhs` overflow.
             Self(vshlq_u8(self.0, vnegq_s8(vreinterpretq_s8_u8(rhs.0)))) & rhs.simd_lt(8)
@@ -1363,7 +1363,7 @@
         pick! {
           if #[cfg(target_feature="simd128")] {
             if rhs < 8 { Self(u8x16_shr(self.0, rhs)) } else { Self::ZERO }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_u8(self.0, vmovq_n_s8(-rhs.min(8).cast_signed() as i8)))
@@ -1383,7 +1383,7 @@
             Self(_mm_adds_epu8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_add_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -1415,7 +1415,7 @@
             Self(_mm_subs_epu8(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u8x16_sub_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_u8(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -1450,7 +1450,7 @@
     #[inline]
     pub(crate) fn widening_mul_backend(self, rhs: Self) -> u16x16 {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vmull_u8(vget_low_u8(self.0), vget_low_u8(rhs.0));
             let high_wide_mul = vmull_u8(vget_high_u8(self.0), vget_high_u8(rhs.0));
 
@@ -1487,7 +1487,7 @@
     #[inline]
     pub(crate) fn mul_keep_low_high_backend(self, rhs: Self) -> (Self, Self) {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_u8_u16(
               vmull_u8(vget_low_u8(self.0), vget_low_u8(rhs.0)),
             );
@@ -1570,7 +1570,7 @@
     #[inline]
     pub(crate) fn mul_keep_high_backend(self, rhs: Self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_u8_u16(
               vmull_u8(vget_low_u8(self.0), vget_low_u8(rhs.0)),
             );
@@ -1612,7 +1612,7 @@
     #[inline]
     pub(crate) fn saturating_add_signed_backend(self, rhs: i8x16) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vsqaddq_u8(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_signed(rhs);
@@ -1633,7 +1633,7 @@
                 u8x16(_mm_packus_epi16(lhs.0, rhs.0))
             } else if #[cfg(target_feature = "simd128")] {
                 u8x16(u8x16_narrow_i16x8(lhs.0, rhs.0))
-            } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 let lhs = vqmovun_s16(lhs.0);
                 let rhs = vqmovun_s16(rhs.0);
                 u8x16(vcombine_u8(lhs, rhs))
