$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/libbase/include/android-base/endian.h.orig
+++ vendor/libbase/include/android-base/endian.h
@@ -21,7 +21,12 @@
 /* For __BIONIC__ and __GLIBC__ */
 #include <cfloat>
 
-#if defined(__BIONIC__)
+#if defined(__NetBSD__)
+#include <sys/endian.h>
+#include <netinet/in.h>
+#define htonq(x) htobe64(x)
+#define ntohq(x) be64toh(x)
+#elif defined(__BIONIC__)
 
 #include <sys/endian.h>
 
