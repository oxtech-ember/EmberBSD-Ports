$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/u16x8_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/u16x8_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = uint16x8_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmpeq_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_eq(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vceqq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -50,7 +50,7 @@
             !self.simd_eq(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_ne(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_eq(rhs)
           } else {
             Self::from_array([
@@ -86,7 +86,7 @@
             Self(mask)
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
             Self(vcgtq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -110,7 +110,7 @@
             !self.simd_gt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_gt(rhs)
           } else {
             Self::from_array([
@@ -134,7 +134,7 @@
             !self.simd_lt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_lt(rhs)
           } else {
             Self::from_array([
@@ -158,7 +158,7 @@
             Self(_mm_blendv_epi8(if_false.0, if_true.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_true.0, if_false.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u16(self.0, if_true.0, if_false.0))
           } else {
             generic_bit_blend(self, if_true, if_false)
@@ -173,7 +173,7 @@
             (_mm_movemask_epi8( _mm_packs_epi16(self.0,self.0)) as u32) & 0xff
           } else if #[cfg(target_feature="simd128")] {
             u16x8_bitmask(self.0) as u32
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // set all to 1 if top bit is set, else 0
             let masked = vcltzq_s16(self.cast_signed().0);
 
@@ -203,7 +203,7 @@
             (_mm_movemask_epi8(self.0) & 0b1010101010101010) != 0
           } else if #[cfg(target_feature="simd128")] {
             u16x8_bitmask(self.0) != 0
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             vminvq_s16(self.cast_signed().0) < 0
           } else {
             let v : [u64;2] = cast(self);
@@ -219,7 +219,7 @@
             (_mm_movemask_epi8(self.0) & 0b1010101010101010) == 0b1010101010101010
           } else if #[cfg(target_feature="simd128")] {
             u16x8_bitmask(self.0) == 0b11111111
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             vmaxvq_s16(self.cast_signed().0) < 0
           } else {
             let v : [u64;2] = cast(self);
@@ -235,7 +235,7 @@
             Self(_mm_unpacklo_epi16(self.0, other.0))
           } else if #[cfg(target_feature = "simd128")] {
             Self(u16x8_shuffle::<0, 8, 1, 9, 2, 10, 3, 11>(self.0, other.0))
-          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
             let lhs = vget_low_u16(self.0);
             let rhs = vget_low_u16(other.0);
 
@@ -263,7 +263,7 @@
             Self(_mm_unpackhi_epi16(self.0, other.0))
           } else if #[cfg(target_feature = "simd128")] {
             Self(u16x8_shuffle::<4, 12, 5, 13, 6, 14, 7, 15>(self.0, other.0))
-          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
             let lhs = vget_high_u16(self.0);
             let rhs = vget_high_u16(other.0);
 
@@ -291,7 +291,7 @@
             Self(_mm_permutexvar_epi16(indices.0, self.0))
           } else if #[cfg(any(
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             let self_bytes = cast::<u16x8, u8x16>(self);
@@ -320,7 +320,7 @@
         pick! {
           if #[cfg(any(
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             // Even if the `u8x16::shuffle` implementation is zeroing, our 16-bit to
@@ -450,7 +450,7 @@
               Self(_mm_unpacklo_epi64(b4, b8)),
               Self(_mm_unpackhi_epi64(b4, b8)),
             ]
-         } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+         } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
 
               #[target_feature(enable = "neon")]
               #[inline] fn vtrq32(a : uint16x8_t, b : uint16x8_t) -> (uint16x8_t, uint16x8_t)
@@ -622,7 +622,7 @@
     #[inline]
     pub(crate) fn neg_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+            if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
                 Self(vreinterpretq_u16_s16(vnegq_s16(vreinterpretq_s16_u16(self.0))))
             } else {
                 Self::default() - self
@@ -642,7 +642,7 @@
             Self(_mm_add_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_add(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vaddq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -666,7 +666,7 @@
             Self(_mm_sub_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_sub(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsubq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -690,7 +690,7 @@
             Self(_mm_mullo_epi16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_mul(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmulq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -714,7 +714,7 @@
             Self(_mm_and_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_and(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vandq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -738,7 +738,7 @@
             Self(_mm_or_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_or(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vorrq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -762,7 +762,7 @@
             Self(_mm_xor_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_xor(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(veorq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -791,7 +791,7 @@
             let lo16 = _mm_srli_epi32::<16>(sum32);
             let sum16 = _mm_add_epi16(sum32, lo16);
             _mm_extract_epi16::<0>(sum16) as u16
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vaddvq_u16(self.0)
           } else {
             let arr: [u16; 8] = cast(self);
@@ -828,7 +828,7 @@
             let high_16 = u16x8_shuffle::<1, 0, 0, 0, 0, 0, 0, 0>(reduce_32, reduce_32);
             let reduce_16 = u16x8_mul(reduce_32, high_16);
             u16x8_extract_lane::<0>(reduce_16)
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let high_64 = vextq_u16::<4>(self.0, self.0);
             let reduce_64 = vmulq_u16(self.0, high_64);
             let high_32 = vrev64q_u16(reduce_64);
@@ -859,7 +859,7 @@
             Self(_mm_or_si128(_mm_and_si128(if_one.0, self.0), _mm_andnot_si128(self.0, if_zero.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_one.0, if_zero.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u16(self.0, if_one.0, if_zero.0))
           } else {
             generic_bit_blend(self, if_one, if_zero)
@@ -874,7 +874,7 @@
             // Mask `rhs` to 15 to match `wrapping_shl`.
             let rhs = _mm_and_si128(rhs.0, _mm_set1_epi16(15));
             cast(_mm_sllv_epi16(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             // Mask `rhs` to 15 to match `wrapping_shl`.
             let rhs = vreinterpretq_s16_u16(vandq_u16(rhs.0, vmovq_n_u16(15)));
             Self(vshlq_u16(self.0, rhs))
@@ -905,7 +905,7 @@
             Self(_mm_sll_epi16(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_shl(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 16` to perform wrapping shift and not unbounded shift.
             Self(vshlq_u16(self.0, vmovq_n_s16(rhs as i16 & 15)))
           } else {
@@ -930,7 +930,7 @@
             // Mask `rhs` to 15 to match `wrapping_shr`.
             let rhs = _mm_and_si128(rhs.0, _mm_set1_epi16(15));
             cast(_mm_srlv_epi16(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             // Mask `rhs` to 15 to match `wrapping_shr`, and negate it because
             // there is no shift-right intrinsic.
             let neg_rhs = vnegq_s16(vreinterpretq_s16_u16(vandq_u16(rhs.0, vmovq_n_u16(15))));
@@ -962,7 +962,7 @@
             Self(_mm_srl_epi16(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_shr(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 16` to perform wrapping shift and not unbounded shift.
             Self(vshlq_u16(self.0, vmovq_n_s16( -(rhs as i16 & 15))))
           } else {
@@ -987,7 +987,7 @@
             Self(_mm_max_epu16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_max(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_u16(self.0, rhs.0))
           } else {
             let arr: [u16; 8] = cast(self);
@@ -1013,7 +1013,7 @@
             Self(_mm_min_epu16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_min(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_u16(self.0, rhs.0))
           } else {
             let arr: [u16; 8] = cast(self);
@@ -1043,7 +1043,7 @@
             let lo16 = _mm_srli_epi32::<16>(sum32);
             let sum16 = _mm_max_epu16(sum32, lo16);
             _mm_extract_epi16::<0>(sum16) as u16
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vmaxvq_u16(self.0)
           } else {
             let arr: [u16; 8] = cast(self);
@@ -1072,7 +1072,7 @@
             let lo16 = _mm_srli_epi32::<16>(sum32);
             let sum16 = _mm_min_epu16(sum32, lo16);
             _mm_extract_epi16::<0>(sum16) as u16
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vminvq_u16(self.0)
           } else {
             let arr: [u16; 8] = cast(self);
@@ -1095,7 +1095,7 @@
         pick! {
           if #[cfg(all(target_feature="avx512bw", target_feature="avx512vl"))] {
             cast(_mm_sllv_epi16(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             // The intrinsic has different semantics so we need to mask ourselves.
             Self(vshlq_u16(self.0, vreinterpretq_s16_u16(rhs.0))) & rhs.simd_lt(16)
           } else {
@@ -1124,7 +1124,7 @@
           } else if #[cfg(target_feature="simd128")] {
             // The intrinsic performs wrapping shift so we need to mask the result.
             if rhs >= 16 { Self::ZERO } else { Self(u16x8_shl(self.0, rhs)) }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // The intrinsic has different semantics so we need to saturate `rhs`.
             Self(vshlq_u16(self.0, vmovq_n_s16(rhs.min(16) as i16)))
           } else {
@@ -1147,7 +1147,7 @@
         pick! {
           if #[cfg(all(target_feature="avx512bw", target_feature="avx512vl"))] {
             cast(_mm_srlv_epi16(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // mask to hide `rhs` overflow.
             Self(vshlq_u16(self.0, vnegq_s16(vreinterpretq_s16_u16(rhs.0)))) & rhs.simd_lt(16)
@@ -1176,7 +1176,7 @@
             Self(_mm_srl_epi16(self.0, cast([rhs as u64, 0])))
           } else if #[cfg(target_feature="simd128")] {
             if rhs < 16 { Self(u16x8_shr(self.0, rhs)) } else { Self::ZERO }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_u16(self.0, vmovq_n_s16(-rhs.min(16).cast_signed() as i16)))
@@ -1202,7 +1202,7 @@
             Self(_mm_adds_epu16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_add_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -1226,7 +1226,7 @@
             Self(_mm_subs_epu16(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u16x8_sub_sat(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_u16(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -1264,7 +1264,7 @@
               lo: u32x4(_mm_unpacklo_epi16(low, high)),
               hi: u32x4(_mm_unpackhi_epi16(low, high))
             })
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let lhs_low = vget_low_u16(self.0);
             let rhs_low = vget_low_u16(rhs.0);
 
@@ -1302,7 +1302,7 @@
               Self(u16x8_shuffle::<0, 2, 4, 6, 8, 10, 12, 14>(low_wide_mul, high_wide_mul)),
               Self(u16x8_shuffle::<1, 3, 5, 7, 9, 11, 13, 15>(low_wide_mul, high_wide_mul)),
             )
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_u16_u32(
               vmull_u16(vget_low_u16(self.0), vget_low_u16(rhs.0)),
             );
@@ -1363,7 +1363,7 @@
         pick! {
           if #[cfg(target_feature="sse2")] {
             Self(_mm_mulhi_epu16(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let lhs_low = vget_low_u16(self.0);
             let rhs_low = vget_low_u16(rhs.0);
 
@@ -1402,7 +1402,7 @@
     #[inline]
     pub(crate) fn saturating_add_signed_backend(self, rhs: i16x8) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vsqaddq_u16(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_signed(rhs);
