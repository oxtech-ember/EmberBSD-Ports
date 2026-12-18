$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/simd_signed.rs.orig
+++ ../vendor/wide-1.8.0/src/simd_signed.rs
@@ -171,7 +171,7 @@
                     // intrinsics for wrapping and saturating addition, then
                     // compare the results, rather than to use the fallback
                     // overflow check.
-                    if #[cfg(all(target_arch = "aarch64", target_feature = "neon"))] {
+                    if #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))] {
                         let result = self.add_unsigned(rhs);
                         let saturating_result = self.saturating_add_unsigned(rhs);
                         (result, result.simd_ne(saturating_result))
