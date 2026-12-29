$NetBSD$

Avoid redeclaring os_file_handle in the BSD platform header.

--- core/shared/platform/freebsd/platform_internal.h.orig
+++ core/shared/platform/freebsd/platform_internal.h
@@ -112,7 +112,6 @@
 void
 os_set_signal_number_for_blocking_op(int signo);
 
-typedef int os_file_handle;
 
 static inline os_file_handle
 os_get_invalid_handle(void)
