$NetBSD$

Avoid mlock on NetBSD/AArch64 while 11.2 kernels predating the L3
reference fix (EmberBSD ab89cc80ea8) are in use.

--- common/ringbuffer.c.orig
+++ common/ringbuffer.c
@@ -21,4 +21,5 @@
 */

+#include <errno.h>
 #include <stdlib.h>
 #include <string.h>
@@ -139,4 +140,8 @@
 jack_ringbuffer_mlock (jack_ringbuffer_t * rb)
 {
+#if defined(__NetBSD__) && defined(__aarch64__)
+    errno = ENOTSUP;
+    return -1;
+#else
 #ifdef USE_MLOCK
 	if (mlock (rb->buf, rb->size)) {
@@ -146,4 +151,5 @@
 	rb->mlocked = 1;
 	return 0;
+#endif
 }

