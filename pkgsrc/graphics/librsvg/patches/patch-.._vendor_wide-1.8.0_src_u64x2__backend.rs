$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/u64x2_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/u64x2_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = uint64x2_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmpeq_epi64(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u64x2_eq(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vceqq_u64(self.0, rhs.0))
           } else {
             let s: [u64;2] = cast(self);
@@ -46,7 +46,7 @@
             !self.simd_eq(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(u64x2_ne(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_eq(rhs)
           } else {
             let s: [u64;2] = cast(self);
@@ -72,7 +72,7 @@
             // no unsigned gt so inverting the high bit will get the correct result
             let highbit = u64x2::splat(1 << 63);
             Self(_mm_cmpgt_epi64((self ^ highbit).0, (rhs ^ highbit).0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vcgtq_u64(self.0, rhs.0))
           } else {
             // u64x2_gt on WASM is not a thing. https://github.com/WebAssembly/simd/pull/414
@@ -91,7 +91,7 @@
         pick! {
           if #[cfg(target_feature="sse4.1")] {
             !self.simd_gt(rhs)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_gt(rhs)
           } else {
             let s: [u64;2] = cast(self);
@@ -109,7 +109,7 @@
         pick! {
           if #[cfg(target_feature="sse4.1")] {
             !self.simd_lt(rhs)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_lt(rhs)
           } else {
             let s: [u64;2] = cast(self);
@@ -129,7 +129,7 @@
             Self(_mm_blendv_epi8(if_false.0, if_true.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_true.0, if_false.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u64(self.0, if_true.0, if_false.0))
           } else {
             generic_bit_blend(self, if_true, if_false)
@@ -190,7 +190,7 @@
             Self(_mm_unpacklo_epi64(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_shuffle::<0, 2>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vzip1q_u64(self.0, other.0))
           } else {
             Self::from_array([self.as_array()[0], other.as_array()[0]])
@@ -205,7 +205,7 @@
             Self(_mm_unpackhi_epi64(self.0, other.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_shuffle::<1, 3>(self.0, other.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vzip2q_u64(self.0, other.0))
           } else {
             Self::from_array([self.as_array()[1], other.as_array()[1]])
@@ -230,7 +230,7 @@
             // We can assume that each index is either `0` or `1`, and negating that
             // always gives us either all bits zero or all bits one.
             (-indices).select(e1, e0)
-          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))]{
+          } else if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))]{
             let e0 = Self(vdupq_n_u64(vget_lane_u64::<0>(vget_low_u64(self.0))));
             let e1 = Self(vdupq_n_u64(vget_lane_u64::<0>(vget_high_u64(self.0))));
 
@@ -338,7 +338,7 @@
         pick! {
           if #[cfg(any(
             target_feature="sse2",
-            all(target_feature="neon",target_arch="aarch64"),
+            all(target_feature="neon",target_arch="aarch64",target_endian="little"),
             target_feature="simd128",
           ))] {
             // TODO: Remove the casts once unpack functions exist for `Self`.
@@ -445,7 +445,7 @@
     #[inline]
     pub(crate) fn neg_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+            if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
                 Self(vreinterpretq_u64_s64(vnegq_s64(vreinterpretq_s64_u64(self.0))))
             } else {
                 Self::default() - self
@@ -465,7 +465,7 @@
             Self(_mm_add_epi64(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u64x2_add(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vaddq_u64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -483,7 +483,7 @@
             Self(_mm_sub_epi64(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(u64x2_sub(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vsubq_u64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -518,7 +518,7 @@
             Self(_mm_and_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_and(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vandq_u64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -536,7 +536,7 @@
             Self(_mm_or_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_or(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vorrq_u64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -554,7 +554,7 @@
             Self(_mm_xor_si128(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_xor(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(veorq_u64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -571,7 +571,7 @@
           if #[cfg(any(target_feature="sse2", target_feature="simd128"))] {
             let array: [u64; 2] = cast(self);
             array[0].wrapping_add(array[1])
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vgetq_lane_u64(self.0, 0).wrapping_add(vgetq_lane_u64(self.0, 1))
           } else {
             self.0.arr[0].wrapping_add(self.0.arr[1])
@@ -585,7 +585,7 @@
           if #[cfg(any(target_feature="sse2", target_feature="simd128"))] {
             let array: [u64; 2] = cast(self);
             array[0].wrapping_mul(array[1])
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vgetq_lane_u64(self.0, 0).wrapping_mul(vgetq_lane_u64(self.0, 1))
           } else {
             self.0.arr[0].wrapping_mul(self.0.arr[1])
@@ -600,7 +600,7 @@
             Self(_mm_or_si128(_mm_and_si128(if_one.0, self.0), _mm_andnot_si128(self.0, if_zero.0)))
           } else if #[cfg(target_feature="simd128")] {
             Self(v128_bitselect(if_one.0, if_zero.0, self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vbslq_u64(self.0, if_one.0, if_zero.0))
           } else {
             generic_bit_blend(self, if_one, if_zero)
@@ -615,7 +615,7 @@
             // mask the shift count to 63 to have same behavior on all platforms
             let shift_by = rhs & Self::splat(63);
             Self(_mm_sllv_epi64(self.0, shift_by.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // mask the shift count to 63 to have same behavior on all platforms
             let shift_by = vreinterpretq_s64_u64(vandq_u64(rhs.0, vmovq_n_u64(63)));
             Self(vshlq_u64(self.0, shift_by))
@@ -639,7 +639,7 @@
             Self(_mm_sll_epi64(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(u64x2_shl(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 64` to perform wrapping shift and not unbounded shift.
             Self(vshlq_u64(self.0, vmovq_n_s64(rhs as i64 & 63)))
           } else {
@@ -658,7 +658,7 @@
             // mask the shift count to 63 to have same behavior on all platforms
             let shift_by = rhs & Self::splat(63);
             Self(_mm_srlv_epi64(self.0, shift_by.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // mask the shift count to 63 to have same behavior on all platforms
             // no right shift, have to pass negative value to left shift on neon
             let shift_by = vnegq_s64(vreinterpretq_s64_u64(vandq_u64(rhs.0, vmovq_n_u64(63))));
@@ -683,7 +683,7 @@
             Self(_mm_srl_epi64(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(u64x2_shr(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 64` to perform wrapping shift and not unbounded shift.
             Self(vshlq_u64(self.0, vmovq_n_s64(-(rhs as i64 & 63))))
           } else {
@@ -711,7 +711,7 @@
           if #[cfg(any(target_feature="sse2", target_feature="simd128"))] {
             let array: [u64; 2] = cast(self);
             array[0].max(array[1])
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vgetq_lane_u64(self.0, 0).max(vgetq_lane_u64(self.0, 1))
           } else {
             self.0.arr[0].max(self.0.arr[1])
@@ -725,7 +725,7 @@
           if #[cfg(any(target_feature="sse2", target_feature="simd128"))] {
             let array: [u64; 2] = cast(self);
             array[0].min(array[1])
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vgetq_lane_u64(self.0, 0).min(vgetq_lane_u64(self.0, 1))
           } else {
             self.0.arr[0].min(self.0.arr[1])
@@ -738,7 +738,7 @@
         pick! {
           if #[cfg(target_feature="avx2")] {
             Self(_mm_sllv_epi64(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // The intrinsic has different semantics so we need to mask ourselves.
             Self(vshlq_u64(self.0, vreinterpretq_s64_u64(rhs.0))) & rhs.simd_lt(64)
           } else {
@@ -757,7 +757,7 @@
           } else if #[cfg(target_feature="simd128")] {
             // The intrinsic performs wrapping shift so we need to mask the result.
             Self(u64x2_shl(self.0, rhs)) & Self::splat(rhs as u64).simd_lt(64)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vshlq_u64(self.0, vmovq_n_s64(rhs.min(64) as i64)))
           } else {
             Self::from_array([
@@ -773,7 +773,7 @@
         pick! {
           if #[cfg(target_feature="avx2")] {
             Self(_mm_srlv_epi64(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // mask to hide `rhs` overflow.
             Self(vshlq_u64(self.0, vnegq_s64(vreinterpretq_s64_u64(rhs.0)))) & rhs.simd_lt(64)
@@ -792,7 +792,7 @@
             Self(_mm_srl_epi64(self.0, cast([rhs as u64, 0])))
           } else if #[cfg(target_feature="simd128")] {
             if rhs < 64 { Self(u64x2_shr(self.0, rhs)) } else { Self::ZERO }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_u64(self.0, vmovq_n_s64(-rhs.min(64).cast_signed() as i64)))
@@ -813,7 +813,7 @@
             let overflow = result.simd_lt(self);
             // Return `MAX` (all bits set) if overflow occurs.
             result | overflow
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_u64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -832,7 +832,7 @@
             let no_overflow = result.simd_le(self);
             // Return `0` (no bits set) if overflow occurs.
             result & no_overflow
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_u64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -902,7 +902,7 @@
     #[inline]
     pub(crate) fn saturating_add_signed_backend(self, rhs: i64x2) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vsqaddq_u64(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_signed(rhs);
