$NetBSD$

Use portable atomic operations for shared pointers. Make the Groot monitor optional.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- nav2_costmap_2d/include/nav2_costmap_2d/footprint_subscriber.hpp.orig
+++ nav2_costmap_2d/include/nav2_costmap_2d/footprint_subscriber.hpp
@@ -93,7 +93,7 @@
   std::string robot_base_frame_;
   double transform_tolerance_;
   std::atomic_bool footprint_received_{false};
-  std::atomic<geometry_msgs::msg::PolygonStamped::ConstSharedPtr> footprint_;
+  geometry_msgs::msg::PolygonStamped::ConstSharedPtr footprint_;
   nav2::Subscription<geometry_msgs::msg::PolygonStamped>::SharedPtr footprint_sub_;
 };
 
