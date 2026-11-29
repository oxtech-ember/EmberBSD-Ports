$NetBSD: patch-src_zm__utils.cpp,v 1.5 2026/07/30 12:36:00 gdt Exp $

Use the scalar implementation on ARM systems without a supported NEON query.

--- src/zm_utils.cpp.orig
+++ src/zm_utils.cpp
@@ -291,8 +291,8 @@
   elf_aux_info(AT_HWCAP, &auxval, sizeof(auxval));
   if (auxval & HWCAP_NEON) {
 #else
-  {
-#error Unsupported OS.
+#   warning COULD NOT DETECT NEON - ASSUMING NOT PRESENT
+    if (0) {
 #endif
     Debug(1,"Detected ARM (AArch32) processor with Neon");
     neonversion = 1;
