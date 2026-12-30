$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/selinux/libsepol/src/private.h.orig
+++ vendor/selinux/libsepol/src/private.h
@@ -4,7 +4,11 @@
 
 #include <sepol/policydb/policydb.h>
 
-#ifdef __APPLE__
+#if defined(__NetBSD__)
+#include <sys/endian.h>
+#define __BYTE_ORDER _BYTE_ORDER
+#define __LITTLE_ENDIAN _LITTLE_ENDIAN
+#elif defined(__APPLE__)
 #include <sys/types.h>
 #include <machine/endian.h>
 #else
