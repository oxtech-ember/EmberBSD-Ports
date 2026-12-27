$NetBSD$

Copy environment scripts from buildlink without exporting host symlinks.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- ament_cmake_core/cmake/environment_hooks/ament_environment_hooks.cmake.orig
+++ ament_cmake_core/cmake/environment_hooks/ament_environment_hooks.cmake
@@ -66,6 +66,14 @@
         "${CMAKE_CURRENT_BINARY_DIR}/ament_cmake_environment_hooks/${hook_filename}")
     endif()
 
+    # CMake preserves symlinks for install(FILES). A buildlink symlink
+    # refers to the build host. Stage the contents under the hook name.
+    if(IS_SYMLINK "${hook}")
+      set(hook_copy "${CMAKE_CURRENT_BINARY_DIR}/ament_cmake_environment_hooks/${hook_filename}")
+      configure_file("${hook}" "${hook_copy}" COPYONLY)
+      set(hook "${hook_copy}")
+    endif()
+
     # install hook file
     install(
       FILES "${hook}"
