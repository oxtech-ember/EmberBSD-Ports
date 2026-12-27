$NetBSD$

Use standard locks on NetBSD. Build the native manager without the rclpy tools.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- hardware_interface/include/hardware_interface/types/statistics_types.hpp.orig
+++ hardware_interface/include/hardware_interface/types/statistics_types.hpp
@@ -31,7 +31,7 @@
 
 #include "hardware_interface/introspection.hpp"
 #include "hardware_interface/types/statistic_data.hpp"
-#if !defined(_WIN32) && !defined(__APPLE__)
+#if !defined(_WIN32) && !defined(__NetBSD__) && !defined(__APPLE__)
 #include "realtime_tools/mutex.hpp"
 #define DEFAULT_MUTEX realtime_tools::prio_inherit_mutex
 #else
