$NetBSD$

Use the pkgsrc optimization and debug settings. Upstream -g records
the build host's Clang resource directory in the installed ELF files.

--- src/common.mak.orig
+++ src/common.mak
@@ -261 +261 @@
-  CXXFLAGS	 += -g -O2
+  # Use the compiler flags supplied by pkgsrc.
