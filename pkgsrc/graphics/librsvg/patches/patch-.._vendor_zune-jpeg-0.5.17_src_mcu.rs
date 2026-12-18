$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for zune-jpeg-0.5.17 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/zune-jpeg-0.5.17/src/mcu.rs.orig
+++ ../vendor/zune-jpeg-0.5.17/src/mcu.rs
@@ -1459,7 +1459,7 @@
         // most cache lines anyways even if we did a partial write with the exact length of the
         // coefficient data which was written into `tmp`.
         let mut prev_len: u16 = 64;
-        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
         let use_neon = self.options.use_neon();
         #[cfg(all(feature = "x86", all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2")))]
         let use_avx2 = self.options.use_avx2();
@@ -1626,7 +1626,7 @@
                     let stride = blk.stride;
 
                     if len <= 1 {
-                        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+                        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
                         if use_neon {
                             // SAFETY: use_neon checks CPU support above.
                             unsafe {
@@ -1647,7 +1647,7 @@
                         }
                         (self.idct_1x1_func)(tmp, idct_pos, stride);
                     } else if len <= 10 {
-                        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+                        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
                         if use_neon {
                             // SAFETY: use_neon checks CPU support above.
                             unsafe {
@@ -1668,7 +1668,7 @@
                         }
                         (self.idct_4x4_func)(tmp, idct_pos, stride);
                     } else {
-                        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+                        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
                         if use_neon {
                             // SAFETY: use_neon checks CPU support above.
                             unsafe {
@@ -1875,7 +1875,7 @@
                             let stride = component.width_stride;
 
                             if len <= 1 {
-                                #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+                                #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
                                 if use_neon {
                                     // SAFETY: use_neon checks CPU support above.
                                     unsafe {
@@ -1896,7 +1896,7 @@
                                 }
                                 (self.idct_1x1_func)(tmp, idct_pos, stride);
                             } else if len <= 10 {
-                                #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+                                #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
                                 if use_neon {
                                     // SAFETY: use_neon checks CPU support above.
                                     unsafe {
@@ -1917,7 +1917,7 @@
                                 }
                                 (self.idct_4x4_func)(tmp, idct_pos, stride);
                             } else {
-                                #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+                                #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
                                 if use_neon {
                                     // SAFETY: use_neon checks CPU support above.
                                     unsafe {
@@ -2576,16 +2576,16 @@
         let comps = &mut self.components[..];
 
         #[cfg(any(
-            all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")),
+            all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")),
             all(feature = "x86", all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2"))
         ))]
         let out_cs = self.options.jpeg_get_out_colorspace();
         #[cfg(any(
-            all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")),
+            all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")),
             all(feature = "x86", all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2"))
         ))]
         let use_fused_h1v2 = {
-            #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+            #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
             {
                 self.options.use_neon()
             }
@@ -2595,7 +2595,7 @@
             }
         };
         #[cfg(any(
-            all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")),
+            all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")),
             all(feature = "x86", all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2"))
         ))]
         if self.is_interleaved
@@ -2620,7 +2620,7 @@
             && comps[1].raw_coeff.len() == 8 * padded_width
             && comps[2].raw_coeff.len() == 8 * padded_width
         {
-            #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+            #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
             use crate::color_convert::neon64::ycbcr_h1v2_pair_neon as ycbcr_h1v2_pair;
             #[cfg(all(feature = "x86", all(any(target_arch = "x86", target_arch = "x86_64"), target_feature = "sse2")))]
             use crate::color_convert::avx::ycbcr_h1v2_pair_avx2 as ycbcr_h1v2_pair;
@@ -2729,7 +2729,7 @@
             return Ok(());
         }
 
-        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon")))]
+        #[cfg(all(feature = "neon", all(target_arch = "aarch64", target_feature = "neon", target_endian = "little")))]
         if self.is_interleaved
             && self.options.use_neon()
             && self.input_colorspace == ColorSpace::YCbCr
