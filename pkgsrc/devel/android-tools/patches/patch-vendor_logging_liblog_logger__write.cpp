$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/logging/liblog/logger_write.cpp.orig
+++ vendor/logging/liblog/logger_write.cpp
@@ -29,6 +29,7 @@
 #include <android/set_abort_message.h>
 #endif
 
+#include <stdlib.h>
 #include <atomic>
 
 #include <android-base/errno_restorer.h>
@@ -118,7 +119,7 @@
 }
 
 // BSD-based systems like Android/macOS have getprogname(). Others need us to provide one.
-#if !defined(__APPLE__) && !defined(__BIONIC__)
+#if !defined(__APPLE__) && !defined(__BIONIC__) && !defined(__NetBSD__)
 static const char* getprogname() {
 #ifdef _WIN32
   static bool first = true;
