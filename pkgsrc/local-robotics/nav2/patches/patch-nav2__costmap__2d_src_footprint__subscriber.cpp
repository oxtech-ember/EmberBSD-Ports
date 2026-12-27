$NetBSD$

Use portable atomic operations for shared pointers. Make the Groot monitor optional.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- nav2_costmap_2d/src/footprint_subscriber.cpp.orig
+++ nav2_costmap_2d/src/footprint_subscriber.cpp
@@ -31,7 +31,7 @@
     return false;
   }
 
-  auto current_footprint = footprint_.load();
+  auto current_footprint = std::atomic_load(&footprint_);
   if (!current_footprint) {
     return false;
   }
@@ -77,7 +77,7 @@
 FootprintSubscriber::footprint_callback(
   const geometry_msgs::msg::PolygonStamped::ConstSharedPtr & msg)
 {
-  footprint_.store(msg);
+  std::atomic_store(&footprint_, msg);
   if (!footprint_received_.load()) {
     footprint_received_.store(true);
   }
