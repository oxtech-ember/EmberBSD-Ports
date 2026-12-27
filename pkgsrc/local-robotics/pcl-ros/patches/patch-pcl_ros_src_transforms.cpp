$NetBSD$

Read the optional distance field only when it exists.

--- pcl_ros/src/transforms.cpp.orig
+++ pcl_ros/src/transforms.cpp
@@ -179,9 +179,12 @@
     Eigen::Vector4f pt_out;
 
     bool max_range_point = false;
-    int distance_ptr_offset = i * in.point_step + in.fields[dist_idx].offset;
-    const float * distance_ptr = (dist_idx < 0 ?
-      NULL : reinterpret_cast<const float *>(&in.data[distance_ptr_offset]));
+    size_t distance_ptr_offset = 0;
+    const float * distance_ptr = nullptr;
+    if (dist_idx >= 0) {
+      distance_ptr_offset = i * in.point_step + in.fields[dist_idx].offset;
+      distance_ptr = reinterpret_cast<const float *>(&in.data[distance_ptr_offset]);
+    }
     if (!std::isfinite(pt[0]) || !std::isfinite(pt[1]) || !std::isfinite(pt[2])) {
       if (distance_ptr == NULL || !std::isfinite(*distance_ptr)) {  // Invalid point
         pt_out = pt;
