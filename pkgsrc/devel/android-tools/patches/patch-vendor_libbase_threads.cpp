$NetBSD$

Use the kernel thread ID to distinguish the adb event loop from workers.

--- vendor/libbase/threads.cpp.orig
+++ vendor/libbase/threads.cpp
@@ -19,7 +19,9 @@
 #include <stdint.h>
 #include <unistd.h>
 
-#if defined(__APPLE__)
+#if defined(__NetBSD__)
+#include <lwp.h>
+#elif defined(__APPLE__)
 #include <pthread.h>
 #elif defined(__linux__) && !defined(__ANDROID__)
 #include <syscall.h>
@@ -33,6 +35,8 @@
 uint64_t GetThreadId() {
 #if defined(__BIONIC__) || defined(__EMSCRIPTEN__)
   return gettid();
+#elif defined(__NetBSD__)
+  return _lwp_self();
 #elif defined(__APPLE__)
   uint64_t tid;
   pthread_threadid_np(NULL, &tid);
