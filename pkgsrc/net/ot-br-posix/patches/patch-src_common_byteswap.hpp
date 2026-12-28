$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/common/byteswap.hpp.orig
+++ src/common/byteswap.hpp
@@ -57,9 +57,8 @@
 #define be64toh(x) OSSwapBigToHostInt64(x)
 #define le64toh(x) OSSwapLittleToHostInt64(x)
 #else
+#if defined(__linux__)
 #include <byteswap.h>
-
-#if defined(__linux__)
 #include <endian.h>
 #elif defined(__FreeBSD__) || defined(__NetBSD__)
 #include <sys/endian.h>
