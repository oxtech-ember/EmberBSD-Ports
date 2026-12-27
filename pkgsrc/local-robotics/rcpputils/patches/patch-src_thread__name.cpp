$NetBSD$

Use the NetBSD thread naming API with a constant format string.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- src/thread_name.cpp.orig
+++ src/thread_name.cpp
@@ -75,6 +75,8 @@
   }
 #if defined(__APPLE__)
   int rc = pthread_setname_np(thread_name_ptr);
+#elif defined(__NetBSD__)
+  int rc = pthread_setname_np(pthread_self(), "%s", const_cast<char *>(thread_name_ptr));
 #else  // posix
   int rc = pthread_setname_np(pthread_self(), thread_name_ptr);
 #endif  // defined(__APPLE__)
