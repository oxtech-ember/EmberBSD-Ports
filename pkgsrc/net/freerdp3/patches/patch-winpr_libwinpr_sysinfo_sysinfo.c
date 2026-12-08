$NetBSD$

Include NetBSD in the existing POSIX monotonic clock path.

--- winpr/libwinpr/sysinfo/sysinfo.c.orig
+++ winpr/libwinpr/sysinfo/sysinfo.c
@@ -48,7 +48,8 @@
 #endif
 
 #if !defined(_WIN32)
-#if (defined(_POSIX_C_SOURCE) && (_POSIX_C_SOURCE >= 199309L)) || defined(__EMSCRIPTEN__)
+#if (defined(_POSIX_C_SOURCE) && (_POSIX_C_SOURCE >= 199309L)) || defined(__EMSCRIPTEN__) || \
+    defined(__NetBSD__)
 #include <time.h>
 #elif !defined(__APPLE__)
 #include <sys/time.h>
@@ -995,7 +996,8 @@
 UINT64 winpr_GetTickCount64NS(void)
 {
 	UINT64 ticks = 0;
-#if (defined(_POSIX_C_SOURCE) && (_POSIX_C_SOURCE >= 199309L)) || defined(__EMSCRIPTEN__)
+#if (defined(_POSIX_C_SOURCE) && (_POSIX_C_SOURCE >= 199309L)) || defined(__EMSCRIPTEN__) || \
+    defined(__NetBSD__)
 	struct timespec ts = WINPR_C_ARRAY_INIT;
 
 	if (clock_gettime(CLOCK_ID, &ts) == 0)
