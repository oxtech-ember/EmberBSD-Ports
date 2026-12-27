$NetBSD$

Use standard locks on NetBSD. Build the native manager without the rclpy tools.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- controller_manager/include/controller_manager/controller_manager.hpp.orig
+++ controller_manager/include/controller_manager/controller_manager.hpp
@@ -56,7 +56,7 @@
 #include "rclcpp/node.hpp"
 #include "std_msgs/msg/string.hpp"
 
-#if !defined(_WIN32)
+#if !defined(_WIN32) && !defined(__NetBSD__)
 #include "realtime_tools/mutex.hpp"
 #endif
 
@@ -615,7 +615,7 @@
     // *INDENT-OFF*
   public:
     // *INDENT-ON*
-#if !defined(_WIN32)
+#if !defined(_WIN32) && !defined(__NetBSD__)
     using controllers_lock_type = realtime_tools::prio_inherit_recursive_mutex;
 #else
     using controllers_lock_type = std::recursive_mutex;
