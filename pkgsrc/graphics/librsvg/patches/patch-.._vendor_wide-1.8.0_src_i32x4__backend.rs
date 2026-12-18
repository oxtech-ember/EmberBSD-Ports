$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/i32x4_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/i32x4_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = int32x4_t;
   } else {
     #[repr(C, align(16))]
@@ -26,7 +26,7 @@
             Self(_mm_cmplt_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_lt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s32_u32(vcltq_s32(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -46,7 +46,7 @@
             Self(_mm_cmpgt_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s32_u32(vcgtq_s32(self.0, rhs.0)))
           } else {
             Self::from_array([
@@ -66,7 +66,7 @@
             !self.simd_gt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_gt(rhs)
           } else {
             Self::from_array([
@@ -86,7 +86,7 @@
             !self.simd_lt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_lt(rhs)
           } else {
             Self::from_array([
@@ -111,7 +111,7 @@
             // mask the shift count to 31 to have same behavior on all platforms
             let shift_by = _mm_and_si128(rhs.0, _mm_set1_epi32(31));
             Self(_mm_srav_epi32(self.0, shift_by))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // mask the shift count to 31 to have same behavior on all platforms
             // no right shift, have to pass negative value to left shift on neon
             let shift_by = vnegq_s32(vreinterpretq_s32_u32(vandq_u32(rhs.0, vmovq_n_u32(31))));
@@ -138,7 +138,7 @@
             Self(_mm_sra_epi32(self.0, shift))
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_shr(self.0, rhs))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Use `rhs % 32` to perform wrapping shift and not unbounded shift.
             Self(vshlq_s32(self.0, vmovq_n_s32( -(rhs as i32 & 31))))
           } else {
@@ -159,7 +159,7 @@
             Self(_mm_max_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_max(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vmaxq_s32(self.0, rhs.0))
           } else {
             self.simd_lt(rhs).select(rhs, self)
@@ -174,7 +174,7 @@
             Self(_mm_min_epi32(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_min(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vminq_s32(self.0, rhs.0))
           } else {
             self.simd_lt(rhs).select(self, rhs)
@@ -199,7 +199,7 @@
         pick! {
           if #[cfg(target_feature="avx2")] {
             Self(_mm_srav_epi32(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_s32(self.0, vnegq_s32(vreinterpretq_s32_u32(rhs.min(u32x4::splat(32)).0))))
@@ -224,7 +224,7 @@
             Self(_mm_sra_epi32(self.0, cast([rhs as u64, 0])))
           } else if #[cfg(target_feature="simd128")] {
             if rhs < 32 { Self(i32x4_shr(self.0, rhs)) } else { self.is_negative() }
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_s32(self.0, vmovq_n_s32(-rhs.min(32).cast_signed())))
@@ -249,7 +249,7 @@
 
             // If overflow occurs return `MAX` if positive or `MIN` if negative.
             overflow.select(Self::MAX ^ negative, result)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_s32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -272,7 +272,7 @@
 
             // If overflow occurs return `MAX` if positive or `MIN` if negative.
             overflow.select(Self::MAX ^ negative, result)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_s32(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -317,7 +317,7 @@
                 lo: i64x2(i64x2_extmul_low_i32x4(self.0, rhs.0)),
                 hi: i64x2(i64x2_extmul_high_i32x4(self.0, rhs.0)),
               })
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))] {
             i64x4(crate::i64x4_backend::Inner {
               lo: i64x2(vmull_s32(vget_low_s32(self.0), vget_low_s32(rhs.0))),
               hi: i64x2(vmull_s32(vget_high_s32(self.0), vget_high_s32(rhs.0))),
@@ -360,7 +360,7 @@
               u32x4(i32x4_shuffle::<0, 2, 4, 6>(low_wide_mul, high_wide_mul)),
               i32x4(i32x4_shuffle::<1, 3, 5, 7>(low_wide_mul, high_wide_mul)),
             )
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_s32_s64(
               vmull_s32(vget_low_s32(self.0), vget_low_s32(rhs.0)),
             );
@@ -423,7 +423,7 @@
             let high_wide_mul = i64x2_extmul_high_i32x4(self.0, rhs.0);
 
             Self(i32x4_shuffle::<1, 3, 5, 7>(low_wide_mul, high_wide_mul))
-          } else if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          } else if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             let low_wide_mul = vreinterpretq_s32_s64(
               vmull_s32(vget_low_s32(self.0), vget_low_s32(rhs.0)),
             );
@@ -462,7 +462,7 @@
             (self ^ is_negative) - is_negative
           } else if #[cfg(target_feature="simd128")] {
             Self(i32x4_abs(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vabsq_s32(self.0))
           } else {
             let arr: [i32; 4] = cast(self);
@@ -479,7 +479,7 @@
     #[inline]
     pub(crate) fn is_positive_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s32_u32(vcgtzq_s32(self.0)))
           } else {
             self.simd_gt(Self::ZERO)
@@ -490,7 +490,7 @@
     #[inline]
     pub(crate) fn is_negative_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s32_u32(vcltzq_s32(self.0)))
           } else if #[cfg(target_feature = "sse2")] {
             Self(_mm_srai_epi32::<31>(self.0))
@@ -503,7 +503,7 @@
     #[inline]
     pub(crate) fn saturating_neg_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+            if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
                 Self(vqnegq_s32(self.0))
             } else {
                 // Efficient computation of
@@ -516,7 +516,7 @@
     #[inline]
     pub(crate) fn saturating_abs_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vqabsq_s32(self.0))
             } else {
                 // If `self == MIN`, flip all bits to change the result from
@@ -529,7 +529,7 @@
     #[inline]
     pub(crate) fn saturating_add_unsigned_backend(self, rhs: u32x4) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vuqaddq_s32(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_unsigned(rhs);
@@ -550,7 +550,7 @@
             cast(_mm_cvtepi32_ps(self.0))
           } else if #[cfg(target_feature="simd128")] {
             cast(Self(f32x4_convert_i32x4(self.0)))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             cast(Self(vreinterpretq_s32_f32(vcvtq_f32_s32(self.0))))
           } else {
             let arr: [i32; 4] = cast(self);
