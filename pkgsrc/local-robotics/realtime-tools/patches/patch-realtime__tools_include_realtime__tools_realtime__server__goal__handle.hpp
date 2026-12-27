$NetBSD$

Use NetBSD affinity and naming APIs. Use standard locks where priority inheritance is unavailable.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- realtime_tools/include/realtime_tools/realtime_server_goal_handle.hpp.orig
+++ realtime_tools/include/realtime_tools/realtime_server_goal_handle.hpp
@@ -39,7 +39,7 @@
 #include "rclcpp_action/server_goal_handle.hpp"
 
 // prio_inherit_mutex uses pthread APIs not available on Windows
-#ifndef _WIN32
+#if !defined(_WIN32) && !defined(__NetBSD__)
 #include "realtime_tools/mutex.hpp"
 #else
 #include <mutex>
@@ -47,7 +47,7 @@
 
 namespace realtime_tools
 {
-#ifndef _WIN32
+#if !defined(_WIN32) && !defined(__NetBSD__)
 using rt_server_goal_handle_mutex = prio_inherit_mutex;
 #else
 using rt_server_goal_handle_mutex = std::mutex;
