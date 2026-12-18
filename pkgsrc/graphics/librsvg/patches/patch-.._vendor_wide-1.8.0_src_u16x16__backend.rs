$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/u16x16_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/u16x16_backend.rs
@@ -176,7 +176,7 @@
             Self(_mm256_permutexvar_epi16(indices.0, self.0))
           } else if #[cfg(any(
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             let self_bytes = cast::<u16x16, u8x32>(self);
@@ -205,7 +205,7 @@
         pick! {
           if #[cfg(any(
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             // Even if the `u8x32::shuffle` implementation is zeroing, our 16-bit to
