$NetBSD$

Do not use little-endian-only NEON intrinsics on big-endian AArch64.
Origin: pkgsrc big-endian patches; refreshed for wide-1.8.0 by EmberBSD
(AI-assisted). Newly added matching branches use the same scalar fallback.
Not submitted upstream; big-endian execution has not been validated here.

--- ../vendor/wide-1.8.0/src/lib.rs.orig
+++ ../vendor/wide-1.8.0/src/lib.rs
@@ -237,7 +237,7 @@
 mod backend_imports {
     //! Exports items that should be imported by all SIMD-type backend modules.
 
-    #[cfg(all(target_feature = "neon", target_arch = "aarch64"))]
+    #[cfg(all(target_feature = "neon", target_arch = "aarch64", target_endian = "little"))]
     pub use core::arch::aarch64::*;
     #[cfg(target_feature = "simd128")]
     pub use core::arch::wasm32::*;
