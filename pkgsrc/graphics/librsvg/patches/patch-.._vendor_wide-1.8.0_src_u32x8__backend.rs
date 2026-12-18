$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/u32x8_backend.rs.orig
+++ ../vendor/wide-1.8.0/src/u32x8_backend.rs
@@ -163,7 +163,7 @@
             Self(_mm256_permutevar8x32_epi32(self.0, indices.0))
           } else if #[cfg(any(
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             let self_bytes = cast::<u32x8, u8x32>(self);
@@ -192,7 +192,7 @@
         pick! {
           if #[cfg(any(
             target_feature = "ssse3",
-            all(target_arch = "aarch64", target_feature = "neon"),
+            all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"),
             target_feature = "simd128",
           ))] {
             // Even if the `u8x32::shuffle` implementation is zeroing, our 32-bit to
