$NetBSD$

Use portable atomic operations for shared pointers. Make the Groot monitor optional.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- nav2_costmap_2d/include/nav2_costmap_2d/layered_costmap.hpp.orig
+++ nav2_costmap_2d/include/nav2_costmap_2d/layered_costmap.hpp
@@ -190,7 +190,7 @@
   /** @brief Returns the latest footprint stored with setFootprint(). */
   const std::vector<geometry_msgs::msg::Point> & getFootprint()
   {
-    return *footprint_.load();
+    return *std::atomic_load(&footprint_);
   }
 
   /** @brief The radius of a circle centered at the origin of the
@@ -231,7 +231,7 @@
   bool initialized_;
   bool size_locked_;
   std::atomic<double> circumscribed_radius_, inscribed_radius_;
-  std::atomic<std::shared_ptr<std::vector<geometry_msgs::msg::Point>>> footprint_;
+  std::shared_ptr<std::vector<geometry_msgs::msg::Point>> footprint_;
 };
 
 }  // namespace nav2_costmap_2d
