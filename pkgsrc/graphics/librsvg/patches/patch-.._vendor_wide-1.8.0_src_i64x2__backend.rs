$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/i64x2_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/i64x2_backend.rs
@@ -5,7 +5,7 @@
     pub(crate) type Inner = __m128i;
   } else if #[cfg(target_feature="simd128")] {
     pub(crate) type Inner = v128;
-  } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+  } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
     pub(crate) type Inner = int64x2_t;
   } else {
     #[repr(C, align(16))]
@@ -27,7 +27,7 @@
             Self(_mm_cmpgt_epi64( rhs.0, self.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_lt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s64_u64(vcltq_s64(self.0, rhs.0)))
           } else {
             let s: [i64;2] = cast(self);
@@ -47,7 +47,7 @@
             Self(_mm_cmpgt_epi64(self.0, rhs.0))
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_gt(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vreinterpretq_s64_u64(vcgtq_s64(self.0, rhs.0)))
           } else {
             let s: [i64;2] = cast(self);
@@ -67,7 +67,7 @@
             !self.simd_gt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_le(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_gt(rhs)
           } else {
             let s: [i64;2] = cast(self);
@@ -87,7 +87,7 @@
             !self.simd_lt(rhs)
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_ge(self.0, rhs.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             !self.simd_lt(rhs)
           } else {
             let s: [i64;2] = cast(self);
@@ -108,7 +108,7 @@
     #[inline]
     pub(crate) fn shr_backend(self, rhs: u64x2) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // mask the shift count to 63 to have same behavior on all platforms
             // no right shift, have to pass negative value to left shift on neon
             let shift_by = vnegq_s64(vreinterpretq_s64_u64(vandq_u64(rhs.0, vmovq_n_u64(63))));
@@ -155,7 +155,7 @@
           if #[cfg(any(target_feature="sse2", target_feature="simd128"))] {
             let array: [i64; 2] = cast(self);
             array[0].max(array[1])
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vgetq_lane_s64(self.0, 0).max(vgetq_lane_s64(self.0, 1))
           } else {
             self.0.arr[0].max(self.0.arr[1])
@@ -169,7 +169,7 @@
           if #[cfg(any(target_feature="sse2", target_feature="simd128"))] {
             let array: [i64; 2] = cast(self);
             array[0].min(array[1])
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             vgetq_lane_s64(self.0, 0).min(vgetq_lane_s64(self.0, 1))
           } else {
             self.0.arr[0].min(self.0.arr[1])
@@ -180,7 +180,7 @@
     #[inline]
     pub(crate) fn unbounded_shr_backend(self, rhs: u64x2) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // Negate `rhs` because there is no direct shift-right intrinsic, and
             // restrict it to prevent overflow.
             Self(vshlq_s64(self.0, vnegq_s64(vreinterpretq_s64_u64(rhs.min(u64x2::splat(64)).0))))
@@ -221,7 +221,7 @@
 
             // If overflow occurs return `MAX` if positive or `MIN` if negative.
             overflow.select(Self::MAX ^ negative, result)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqaddq_s64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -242,7 +242,7 @@
 
             // If overflow occurs return `MAX` if positive or `MIN` if negative.
             overflow.select(Self::MAX ^ negative, result)
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vqsubq_s64(self.0, rhs.0))
           } else {
             Self::from_array([
@@ -321,7 +321,7 @@
             (self ^ is_negative) - is_negative
           } else if #[cfg(target_feature="simd128")] {
             Self(i64x2_abs(self.0))
-          } else if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+          } else if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
             Self(vabsq_s64(self.0))
           } else {
             let arr: [i64; 2] = cast(self);
@@ -337,7 +337,7 @@
     #[inline]
     pub(crate) fn is_positive_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s64_u64(vcgtzq_s64(self.0)))
           } else {
             self.simd_gt(Self::ZERO)
@@ -348,7 +348,7 @@
     #[inline]
     pub(crate) fn is_negative_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             Self(vreinterpretq_s64_u64(vcltzq_s64(self.0)))
           } else if #[cfg(all(target_feature = "avx512f", target_feature = "avx512vl"))] {
             Self(_mm_srai_epi64::<63>(self.0))
@@ -361,7 +361,7 @@
     #[inline]
     pub(crate) fn saturating_neg_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_feature="neon",target_arch="aarch64"))]{
+            if #[cfg(all(target_feature="neon",target_arch="aarch64",target_endian="little"))]{
                 Self(vqnegq_s64(self.0))
             } else {
                 // Efficient computation of
@@ -374,7 +374,7 @@
     #[inline]
     pub(crate) fn saturating_abs_backend(self) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vqabsq_s64(self.0))
             } else {
                 // If `self == MIN`, flip all bits to change the result from
@@ -387,7 +387,7 @@
     #[inline]
     pub(crate) fn saturating_add_unsigned_backend(self, rhs: u64x2) -> Self {
         pick! {
-            if #[cfg(all(target_feature = "neon", target_arch = "aarch64"))] {
+            if #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))] {
                 Self(vuqaddq_s64(self.0, rhs.0))
             } else {
                 let (result, overflow) = self.overflowing_add_unsigned(rhs);
