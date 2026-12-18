$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/u32x4_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/u32x4_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = uint32x4_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmpeq_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_eq(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vceqq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -46,7 +46,7 @@
             !self.simd_eq(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_ne(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_eq(rhs)
           } else {
             Self::from_array([
@@ -74,7 +74,7 @@
             Self(_mm_cmpgt_epi32((self ^ h).0, (rhs ^ h).0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             Self(vcgtq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -94,7 +94,7 @@
             !self.simd_gt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_gt(rhs)
           } else {
             Self::from_array([
@@ -114,7 +114,7 @@
             !self.simd_lt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_lt(rhs)
           } else {
             Self::from_array([
@@ -134,7 +134,7 @@
             Self(_mm_blendv_epi8(if_false.0, if_true.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_true.0, if_false.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u32(self.0, if_true.0, if_false.0))
           } else {
             generic_bit_blend(self, if_true, if_false)
@@ -150,7 +150,7 @@
             _mm_movemask_ps(cast(self.0)) as u32
           } else if #[cfg(target_feature="simd128")] {
             u32x4_bitmask(self.0) as u32
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // set all to 1 if top bit is set, else 0
             let masked = vcltq_s32(self.cast_signed().0, vdupq_n_s32(0));
 
@@ -177,7 +177,7 @@
             _mm_movemask_ps(cast(self.0)) != 0
           } else if #[cfg(target_feature="simd128")] {
             u32x4_bitmask(self.0) != 0
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             // some lanes are negative
             vminvq_s32(self.cast_signed().0) < 0
           } else {
@@ -195,7 +195,7 @@
             _mm_movemask_ps(cast(self.0)) == 0b1111
           } else if #[cfg(target_feature="simd128")] {
             u32x4_bitmask(self.0) == 0b1111
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // all lanes are negative
             vmaxvq_s32(self.cast_signed().0) < 0
           } else {
@@ -212,7 +212,7 @@
             Self(_mm_unpacklo_epi32(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_shuffle::<0, 4, 1, 5>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vzip1q_u32(self.0, other.0))
           } else {
             let s = self.as_array();
@@ -229,7 +229,7 @@
             Self(_mm_unpackhi_epi32(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_shuffle::<2, 6, 3, 7>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vzip2q_u32(self.0, other.0))
           } else {
             let s = self.as_array();
@@ -246,7 +246,7 @@
             cast(_mm_permutevar_ps(cast(self), indices.0))
           } else if #[cfg(any(
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             let self_bytes = cast::<u32x4, u8x16>(self);
@@ -276,7 +276,7 @@
           if #[cfg(any(
             target_feature = "avx",
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             // Even if the `u8x16::shuffle` implementation is zeroing, our 32-bit to
@@ -495,7 +495,7 @@
     #[inline]
     pub(crate) fn neg_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+            if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
                 Self(vreinterpretq_u32_s32(vnegq_s32(vreinterpretq_s32_u32(self.0))))
             } else {
                 Self::default() - self
@@ -515,7 +515,7 @@
             Self(_mm_add_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_add(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vaddq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -535,7 +535,7 @@
             Self(_mm_sub_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_sub(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsubq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -555,7 +555,7 @@
             Self(_mm_mullo_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_mul(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmulq_u32(self.0, rhs.0))
           } else {
             let arr1: [u32; 4] = cast(self);
@@ -577,7 +577,7 @@
             Self(_mm_and_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_and(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vandq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -597,7 +597,7 @@
             Self(_mm_or_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_or(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vorrq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -617,7 +617,7 @@
             Self(_mm_xor_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_xor(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(veorq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -662,7 +662,7 @@
             let high_32 = u32x4_shuffle::<1, 0, 0, 0>(reduce_64, reduce_64);
             let reduce_32 = u32x4_mul(reduce_64, high_32);
             u32x4_extract_lane::<0>(reduce_32)
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let high_64 = vextq_u32::<2>(self.0, self.0);
             let reduce_64 = vmulq_u32(self.0, high_64);
             let high_32 = vrev64q_u32(reduce_64);
@@ -682,7 +682,7 @@
             Self(_mm_or_si128(_mm_and_si128(if_one.0, self.0), _mm_andnot_si128(self.0, if_zero.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_one.0, if_zero.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u32(self.0, if_one.0, if_zero.0))
           } else {
             generic_bit_blend(self, if_one, if_zero)
@@ -697,7 +697,7 @@
             // mask the shift count to 31 to have same behavior on all platforms
             let shift_by = _mm_and_si128(rhs.0, _mm_set1_epi32(31));
             Self(_mm_sllv_epi32(self.0, shift_by))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // mask the shift count to 31 to have same behavior on all platforms
             let shift_by = vreinterpretq_s32_u32(vandq_u32(rhs.0, vmovq_n_u32(31)));
             Self(vshlq_u32(self.0, shift_by))
@@ -723,7 +723,7 @@
             Self(_mm_sll_epi32(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_shl(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 32` to perform wrapping shift and not unbounded shift.
             Self(vshlq_u32(self.0, vmovq_n_s32(rhs as i32 & 31)))
           } else {
@@ -744,7 +744,7 @@
             // mask the shift count to 31 to have same behavior on all platforms
             let shift_by = _mm_and_si128(rhs.0, _mm_set1_epi32(31));
             Self(_mm_srlv_epi32(self.0, shift_by))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // mask the shift count to 31 to have same behavior on all platforms
             // no right shift, have to pass negative value to left shift on neon
             let shift_by = vnegq_s32(vreinterpretq_s32_u32(vandq_u32(rhs.0, vmovq_n_u32(31))));
@@ -771,7 +771,7 @@
             Self(_mm_srl_epi32(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_shr(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 32` to perform wrapping shift and not unbounded shift.
             Self(vshlq_u32(self.0, vmovq_n_s32( -(rhs as i32 & 31))))
           } else {
@@ -792,9 +792,9 @@
             Self(_mm_max_epu32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_max(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_u32(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_u16(self.0, rhs.0))
           } else {
             let arr: [u32; 4] = cast(self);
@@ -816,7 +816,7 @@
             Self(_mm_min_epu32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u32x4_min(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_u32(self.0, rhs.0))
           } else {
             let arr: [u32; 4] = cast(self);
@@ -848,7 +848,7 @@
         pick! {
           if #[cfg(target_feature="avx2")] {
             Self(_mm_sllv_epi32(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // The intrinsic has different semantics so we need to mask ourselves.
             Self(vshlq_u32(self.0, vreinterpretq_s32_u32(rhs.0))) & rhs.simd_lt(32)
           } else {
@@ -873,7 +873,7 @@
           } else if #[cfg(target_feature="simd128")] {
             // The intrinsic performs wrapping shift so we need to mask the result.
             Self(u32x4_shl(self.0, rhs)) & Self::splat(rhs).simd_lt(32)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // The intrinsic has different semantics so we need to saturate `rhs`.
             Self(vshlq_u32(self.0, vmovq_n_s32(rhs.min(32) as i32)))
           } else {
@@ -892,7 +892,7 @@
         pick! {
           if #[cfg(target_feature="avx2")] {
             Self(_mm_srlv_epi32(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // mask to hide `rhs` overflow.
             Self(vshlq_u32(self.0, vnegq_s32(vreinterpretq_s32_u32(rhs.0)))) & rhs.simd_lt(32)
@@ -917,7 +917,7 @@
             Self(_mm_srl_epi32(self.0, cast([rhs as u64, 0])))
           } else if #[cfg(target_feature="simd128")] {
             if rhs < 32 { Self(u32x4_shr(self.0, rhs)) } else { Self::ZERO }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_u32(self.0, vmovq_n_s32(-rhs.min(32).cast_signed())))
@@ -940,7 +940,7 @@
             let overflow = result.simd_lt(self);
             // Return `MAX` (all bits set) if overflow occurs.
             result | overflow
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -961,7 +961,7 @@
             let no_overflow = result.simd_le(self);
             // Return `0` (no bits set) if overflow occurs.
             result & no_overflow
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_u32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -1005,7 +1005,7 @@
               lo: u64x2(u64x2_extmul_low_u32x4(self.0, rhs.0)),
               hi: u64x2(u64x2_extmul_high_u32x4(self.0, rhs.0)),
             })
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             u64x4(crate::u64x4_backend::Inner {
               lo: u64x2(vmull_u32(vget_low_u32(self.0), vget_low_u32(rhs.0))),
               hi: u64x2(vmull_u32(vget_high_u32(self.0), vget_high_u32(rhs.0))),
@@ -1046,7 +1046,7 @@
               Self(u32x4_shuffle::<0, 2, 4, 6>(low_wide_mul, high_wide_mul)),
               Self(u32x4_shuffle::<1, 3, 5, 7>(low_wide_mul, high_wide_mul)),
             )
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_u32_u64(
               vmull_u32(vget_low_u32(self.0), vget_low_u32(rhs.0)),
             );
@@ -1118,7 +1118,7 @@
             let high = u64x2_extmul_high_u32x4(self.0, rhs.0);
 
             Self(u32x4_shuffle::<1, 3, 5, 7>(low, high))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             let l = vmull_u32(vget_low_u32(self.0), vget_low_u32(rhs.0));
             let h = vmull_u32(vget_high_u32(self.0), vget_high_u32(rhs.0));
             u32x4(vcombine_u32(vshrn_n_u64(l,32), vshrn_n_u64(h,32)))
@@ -1143,7 +1143,7 @@
     #[inline]
     pub(crate) fn saturating_add_signed_backend(self, rhs: i32x4) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vsqaddq_u32(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_signed(rhs);
