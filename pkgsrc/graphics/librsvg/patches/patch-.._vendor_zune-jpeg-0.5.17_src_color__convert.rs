$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for zune-jpeg-0.5.17 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/zune-jpeg-0.5.17/src/color_convert.rs.orig
+++ ../vendor/zune-jpeg-0.5.17/src/color_convert.rs
@@ -65,9 +65,9 @@
 pub(crate) mod avx;
 #[cfg(not(all(feature = "x86", all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2"))))]
 mod avx;
-#[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+#[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
 pub(crate) mod neon64;
-#[cfg(not(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon"))))]
+#[cfg(not(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))))]
 mod neon64;
 mod scalar;
 
@@ -96,7 +96,7 @@
             _ => None
         };
     }
-    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
     if options.use_neon() {
         use crate::color_convert::neon64::{ycbcr_to_rgb_row_neon, ycbcr_to_rgba_row_neon};
         return match type_need {
@@ -146,7 +146,7 @@
             };
         }
     }
-    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
     {
         if options.use_neon() {
             use crate::color_convert::neon64::{
@@ -402,7 +402,7 @@
     }
 
     #[test]
-    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
     fn neon_bgr_and_bgra_match_scalar() {
         use crate::color_convert::neon64::{ycbcr_to_bgr_neon, ycbcr_to_bgra_neon};
 
@@ -436,7 +436,7 @@
     }
 
     #[test]
-    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+    #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
     fn neon_row_and_fused_converters_match_scalar() {
         use crate::color_convert::neon64::{ycbcr_h1v2_pair_neon, ycbcr_h2v2_pair_neon};
         use crate::upsampler::{choose_hv_samp_function, choose_v_samp_function};
@@ -767,7 +767,7 @@
     #[test]
     #[cfg(not(any(
         all(feature = "x86", all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2")),
-        all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon"))
+        all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))
     )))]
     fn no_simd_build_dispatches_bgr_and_bgra_to_scalar() {
         let options = DecoderOptions::default();
@@ -807,14 +807,14 @@
                 all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2")
             ))]
             let expect_simd = enabled.use_avx2();
-            #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+            #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
             let expect_simd = enabled.use_neon();
             #[cfg(not(any(
                 all(
                     feature = "x86",
                     all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2")
                 ),
-                all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon"))
+                all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little"))
             )))]
             let expect_simd = false;
             assert_eq!(
