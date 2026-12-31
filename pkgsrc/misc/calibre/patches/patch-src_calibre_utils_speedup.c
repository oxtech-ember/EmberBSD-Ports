$NetBSD$

NetBSD takes a void pointer as its pthread_setname_np format argument.

--- src/calibre/utils/speedup.c.orig
+++ src/calibre/utils/speedup.c
@@ -616,7 +616,7 @@
         pthread_set_name_np(pthread_self(), name);
         ret = 0;
 #elif defined(__NetBSD__)
-        ret = pthread_setname_np(pthread_self(), "%s", name);
+        ret = pthread_setname_np(pthread_self(), "%s", (void *)name);
 #else
         ret = pthread_setname_np(pthread_self(), name);
 #endif
