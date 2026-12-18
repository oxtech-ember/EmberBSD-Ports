$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for zune-jpeg-0.5.17 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/zune-jpeg-0.5.17/src/idct.rs.orig
+++ ../vendor/zune-jpeg-0.5.17/src/idct.rs
@@ -69,7 +69,7 @@
             };
         }
     }
-    #[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+    #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
     #[cfg(feature = "neon")]
     {
         if options.use_neon() {
@@ -104,7 +104,7 @@
             };
         }
     }
-    #[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+    #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
     #[cfg(feature = "neon")]
     {
         if options.use_neon() {
@@ -131,7 +131,7 @@
             };
         }
     }
-    #[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+    #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
     #[cfg(feature = "neon")]
     {
         if options.use_neon() {
