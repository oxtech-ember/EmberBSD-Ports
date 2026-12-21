$NetBSD$

NetBSD has alloca() in <stdlib.h> only under _NETBSD_SOURCE, not <alloca.h>.
Declare it explicitly: the build of the host tools needs it.

--- src/3rdparty/chromium/third_party/abseil-cpp/absl/debugging/stacktrace.cc.orig	2026-03-16 11:40:07.000000000 +0000
+++ src/3rdparty/chromium/third_party/abseil-cpp/absl/debugging/stacktrace.cc
@@ -55,6 +55,12 @@
 #ifdef _WIN32
 #include <malloc.h>
 #define ABSL_INTERNAL_HAVE_ALLOCA 1
+#elif defined(__NetBSD__)
+#include <stdlib.h>
+#ifndef alloca
+#define alloca(size) __builtin_alloca(size)
+#endif
+#define ABSL_INTERNAL_HAVE_ALLOCA 1
 #else
 #ifdef __has_include
 #if __has_include(<alloca.h>)
