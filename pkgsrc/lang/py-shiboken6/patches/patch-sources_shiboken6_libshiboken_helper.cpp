$NetBSD$

NetBSD pthread_t is a pointer. Use the pointer conversion for thread IDs.

--- sources/shiboken6/libshiboken/helper.cpp.orig
+++ sources/shiboken6/libshiboken/helper.cpp
@@ -632,5 +632,5 @@
 #if defined(_WIN32)
     return GetCurrentThreadId();
-#elif defined(__APPLE_CC__)
+#elif defined(__APPLE_CC__) || defined(__NetBSD__)
     return reinterpret_cast<ThreadId>(pthread_self());
 #else
