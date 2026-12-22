$NetBSD$

GLib links libpthread. Use its public condition attribute functions.
NetBSD 11.2 headers redirect these calls to libc aliases absent on 11.1.

--- glib/gthread-posix.c.orig
+++ glib/gthread-posix.c
@@ -57,6 +57,12 @@
 #include <errno.h>
 #include <pthread.h>
 
+#if defined (__NetBSD__)
+#undef pthread_condattr_init
+#undef pthread_condattr_setclock
+#undef pthread_condattr_destroy
+#endif
+
 #include <sys/time.h>
 #include <unistd.h>
 
