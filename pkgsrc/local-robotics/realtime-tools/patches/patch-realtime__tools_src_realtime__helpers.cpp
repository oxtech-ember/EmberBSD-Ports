$NetBSD$

Use NetBSD affinity and naming APIs. Use standard locks where priority inheritance is unavailable.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- realtime_tools/src/realtime_helpers.cpp.orig
+++ realtime_tools/src/realtime_helpers.cpp
@@ -32,7 +32,7 @@
 #include <windows.h>
 #else
 #include <sched.h>
-#if defined(__unix__)
+#if defined(__linux__)
 #include <sys/capability.h>
 #endif
 #include <sys/mman.h>
@@ -43,6 +43,7 @@
 #include <cstring>
 #include <fstream>
 #include <iostream>
+#include <memory>
 
 namespace realtime_tools
 {
@@ -127,6 +128,12 @@
 {
 #if defined(_WIN32) || defined(__APPLE__)
   return {false, "Memory locking is not supported on Windows or macOS."};
+#else
+#if !defined(__linux__)
+  if (mlockall(MCL_CURRENT | MCL_FUTURE) == -1) {
+    return {false, std::strerror(errno)};
+  }
+  return {true, "Memory locked successfully!"};
 #else
   auto is_capable = [](cap_value_t v) -> bool {
     bool rc = false;
@@ -170,6 +177,7 @@
     return {true, message};
   }
 #endif
+#endif
 }
 
 std::pair<bool, std::string> set_thread_affinity(
@@ -179,6 +187,25 @@
 #if defined(_WIN32) || defined(__APPLE__)
   message = "Thread affinity is not supported on Windows or macOS.";
   return std::make_pair(false, message);
+#elif defined(__NetBSD__)
+  auto destroy = [](cpuset_t *p) {cpuset_destroy(p);};
+  std::unique_ptr<cpuset_t, decltype(destroy)> mask(cpuset_create(), destroy);
+  if (!mask) {
+    return {false, std::strerror(errno)};
+  }
+  cpuset_zero(mask.get());
+  const auto count = get_number_of_available_processors();
+  for (int core : cores) {
+    if (core < 0 || core >= count || cpuset_set(core, mask.get()) != 0) {
+      return {false, "Invalid processor index"};
+    }
+  }
+  // An empty set removes the affinity restriction on NetBSD.
+  const int error = pthread_setaffinity_np(thread, cpuset_size(mask.get()), mask.get());
+  if (error != 0) {
+    return {false, std::strerror(error)};
+  }
+  return {true, "Thread affinity set successfully!"};
 #else
   auto set_affinity_result_message = [](int result, std::string & msg) -> bool {
     if (result == 0) {
@@ -303,7 +330,11 @@
   std::string t_name = name.substr(0, 15);
   std::string msg =
     (name.length() > 15) ? "Thread name (truncated): " + t_name : "Thread name: " + t_name;
+#if defined(__NetBSD__)
+  int rc = pthread_setname_np(pthread_self(), "%s", t_name.data());
+#else
   int rc = pthread_setname_np(pthread_self(), t_name.c_str());
+#endif
   if (rc == 0) {
     return std::make_pair(true, msg);
   }
