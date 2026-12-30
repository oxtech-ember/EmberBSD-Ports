$NetBSD$

--- src/drawdance/libcommon/dpcommon/threading_qt.cpp.orig
+++ src/drawdance/libcommon/dpcommon/threading_qt.cpp
@@ -23,7 +23,8 @@
 #include "common.h"
 #include "threading.h"
 // Qt doesn't have a way to get a numeric thread id, only a handle.
-#if defined(__EMSCRIPTEN__) || defined(__APPLE__) || defined(__linux__)
+#if defined(__EMSCRIPTEN__) || defined(__APPLE__) || defined(__linux__) \
+    || defined(__NetBSD__)
 #    include <pthread.h>
 #elif defined(_WIN32)
 #    include <windows.h>
@@ -191,7 +192,7 @@
     // Qt doesn't have a way to get a numeric thread id, only a handle.
 #if defined(__EMSCRIPTEN__) || defined(__linux__)
     return static_cast<unsigned long long>(pthread_self());
-#elif defined(__APPLE__)
+#elif defined(__APPLE__) || defined(__NetBSD__)
     return reinterpret_cast<unsigned long long>(pthread_self());
 #elif defined(_WIN32)
     return GetCurrentThreadId();
