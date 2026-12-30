$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/core/libcutils/include/private/fs_config.h.orig
+++ vendor/core/libcutils/include/private/fs_config.h
@@ -26,7 +26,9 @@
 #include <stdint.h>
 #include <unistd.h>
 
+#if defined(__linux__)
 #include <linux/capability.h>
+#endif
 
 /* Rules for directories and files has moved to system/code/libcutils/fs_config.c */
 
