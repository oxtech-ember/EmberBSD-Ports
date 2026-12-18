$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/i8x32_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/i8x32_backend.rs
@@ -246,7 +246,7 @@
     #[inline]
     pub(crate) fn is_positive_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // `neon` has dedicated greater-than-zero intrinsics.
             Self(Inner {
               lo: self.0.lo.is_positive(),
@@ -261,7 +261,7 @@
     #[inline]
     pub(crate) fn is_negative_backend(self) -> Self {
         pick! {
-          if #[cfg(all(target_feature="neon", target_arch="aarch64"))] {
+          if #[cfg(all(target_feature="neon", target_arch="aarch64",target_endian="little"))] {
             // `neon` has dedicated less-than-zero intrinsics.
             Self(Inner {
               lo: self.0.lo.is_negative(),
