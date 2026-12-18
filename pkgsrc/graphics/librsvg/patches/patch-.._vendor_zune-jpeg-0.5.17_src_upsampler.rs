$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for zune-jpeg-0.5.17 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/zune-jpeg-0.5.17/src/upsampler.rs.orig
+++ ../vendor/zune-jpeg-0.5.17/src/upsampler.rs
@@ -90,7 +90,7 @@
 #[cfg(all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2"))]
 #[cfg(feature = "x86")]
 mod avx2;
-#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+#[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
 #[cfg(feature = "neon")]
 mod neon;
 #[cfg(feature = "portable_simd")]
@@ -108,7 +108,7 @@
             unsafe { avx2::upsample_horizontal_avx2(a, b, c, d, e) }
         };
     }
-    #[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+    #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
     #[cfg(feature = "neon")]
     if options.use_neon() {
         return |a: &[i16], b: &[i16], c: &[i16], d: &mut [i16], e: &mut [i16]| {
@@ -131,7 +131,7 @@
             unsafe { avx2::upsample_hv_avx2(a, b, c, d, e) }
         };
     }
-    #[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+    #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
     #[cfg(feature = "neon")]
     if options.use_neon() {
         return |a: &[i16], b: &[i16], c: &[i16], d: &mut [i16], e: &mut [i16]| {
@@ -154,7 +154,7 @@
             unsafe { avx2::upsample_vertical_avx2(a, b, c, d, e) }
         };
     }
-    #[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+    #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
     #[cfg(feature = "neon")]
     if options.use_neon() {
         return |a: &[i16], b: &[i16], c: &[i16], d: &mut [i16], e: &mut [i16]| {
@@ -409,7 +409,7 @@
         }
     }
 
-    #[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
+    #[cfg(all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))]
     #[cfg(feature = "neon")]
     #[cfg(target_feature = "neon")]
     mod neon_impl {
