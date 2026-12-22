$NetBSD$

Use the public libpthread functions for condition attributes.
NetBSD 11.2 headers map them to libc aliases that NetBSD 11.1 lacks.

--- util/qemu-thread-posix.c.orig
+++ util/qemu-thread-posix.c
@@ -22,6 +22,12 @@
 #include <pthread_np.h>
 #endif
 
+#if defined(__NetBSD__)
+#undef pthread_condattr_init
+#undef pthread_condattr_setclock
+#undef pthread_condattr_destroy
+#endif
+
 /*
  * This is not defined on Linux, but the man page indicates
  * the buffer must be at least 16 bytes, including the NUL
