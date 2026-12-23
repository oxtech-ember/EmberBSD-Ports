$NetBSD$

Use the NetBSD thread naming interface.

--- libobs/util/threading-posix.c.orig
+++ libobs/util/threading-posix.c
@@ -260,4 +260,6 @@
 #if defined(__APPLE__)
 	pthread_setname_np(name);
+#elif defined(__NetBSD__)
+	pthread_setname_np(pthread_self(), "%s", (void *)name);
 #elif defined(__FreeBSD__)
 	pthread_set_name_np(pthread_self(), name);
