$NetBSD$

Record the installed prefix of the merged target, not build directories.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- ament_cmake_core/cmake/environment/ament_cmake_environment_package_hook.cmake.orig
+++ ament_cmake_core/cmake/environment/ament_cmake_environment_package_hook.cmake
@@ -26,7 +26,13 @@
 endfunction()
 
 function(ament_cmake_environment_generate_parent_prefix_path_marker)
-  set(prefix_path "$ENV{AMENT_PREFIX_PATH}")
+  if(ROS_MODULE_PREFIX AND ROS_PROVIDER_PREFIX)
+    # All target modules share one installation prefix. The staging and
+    # buildlink directories serve only the build-time lookup.
+    set(prefix_path "${CMAKE_INSTALL_PREFIX}")
+  else()
+    set(prefix_path "$ENV{AMENT_PREFIX_PATH}")
+  endif()
   while(TRUE)
     # replace install prefix with placeholder to avoid embedding absolute paths
     list(FIND prefix_path "${CMAKE_INSTALL_PREFIX}" index)
