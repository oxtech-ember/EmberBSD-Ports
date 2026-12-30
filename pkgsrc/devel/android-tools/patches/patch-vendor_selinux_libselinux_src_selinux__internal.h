$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/selinux/libselinux/src/selinux_internal.h.orig
+++ vendor/selinux/libselinux/src/selinux_internal.h
@@ -17,7 +17,7 @@
 #pragma weak pthread_getspecific
 
 /* Call handler iff the first call.  */
-#ifdef __APPLE__
+#if defined(__APPLE__) || defined(__NetBSD__)
 /* pthread_once_t is a struct on macOS and pthreads are always in libc. */
 #define __selinux_once(ONCE_CONTROL, INIT_FUNCTION) \
 	pthread_once(&(ONCE_CONTROL), (INIT_FUNCTION))
