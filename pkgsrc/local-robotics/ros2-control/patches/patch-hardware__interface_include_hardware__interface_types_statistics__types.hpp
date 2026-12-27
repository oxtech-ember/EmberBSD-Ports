$NetBSD$

Use the standard statistics mutex on NetBSD.
Origin: EmberBSD contributors (AI-assisted).

--- hardware_interface/include/hardware_interface/types/statistics_types.hpp.orig
+++ hardware_interface/include/hardware_interface/types/statistics_types.hpp
@@ -31,14 +31,14 @@
 
 #include "hardware_interface/introspection.hpp"
 #include "hardware_interface/types/statistic_data.hpp"
-#if !defined(_WIN32) && !defined(__APPLE__)
+#if !defined(_WIN32) && !defined(__APPLE__) && !defined(__NetBSD__)
 #include "realtime_tools/mutex.hpp"
 #endif
 
 namespace ros2_control
 {
 /// Default mutex type used by statistics collectors.
-#if !defined(_WIN32) && !defined(__APPLE__)
+#if !defined(_WIN32) && !defined(__APPLE__) && !defined(__NetBSD__)
 using StatisticsMutex = realtime_tools::prio_inherit_mutex;
 #else
 using StatisticsMutex = std::mutex;
