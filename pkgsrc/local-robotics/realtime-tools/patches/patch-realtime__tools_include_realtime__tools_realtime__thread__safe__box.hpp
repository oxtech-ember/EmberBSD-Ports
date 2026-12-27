$NetBSD$

Use NetBSD affinity and naming APIs. Use standard locks where priority inheritance is unavailable.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- realtime_tools/include/realtime_tools/realtime_thread_safe_box.hpp.orig
+++ realtime_tools/include/realtime_tools/realtime_thread_safe_box.hpp
@@ -40,7 +40,7 @@
 #include <utility>
 
 #include "rcpputils/pointer_traits.hpp"
-#ifndef _WIN32
+#if !defined(_WIN32) && !defined(__NetBSD__)
 #include "realtime_tools/mutex.hpp"
 #define DEFAULT_MUTEX realtime_tools::prio_inherit_mutex
 #define RECURSIVE_MUTEX realtime_tools::prio_inherit_recursive_mutex
@@ -203,7 +203,7 @@
     value_ = value;
   }
 
-#ifndef _WIN32
+#if !defined(_WIN32) && !defined(__NetBSD__)
   // TODO(anyone): Fix MSVC issues with SFINAE and enable the code below
 
   /**
