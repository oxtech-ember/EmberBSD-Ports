$NetBSD$

Run the host Wayland scanner with the target protocol descriptions.
Origin: EmberBSD (AI-assisted).

--- build_files/cmake/platform/platform_unix.cmake.orig
+++ build_files/cmake/platform/platform_unix.cmake
@@ -854,5 +854,11 @@
       endif()
     else()
-      pkg_get_variable(WAYLAND_SCANNER wayland-scanner wayland_scanner)
+      if(CMAKE_CROSSCOMPILING AND BLENDER_HOST_TOOLS_DIR)
+        find_program(WAYLAND_SCANNER NAMES wayland-scanner
+          PATHS "${BLENDER_HOST_TOOLS_DIR}"
+          NO_DEFAULT_PATH NO_CMAKE_FIND_ROOT_PATH REQUIRED)
+      else()
+        pkg_get_variable(WAYLAND_SCANNER wayland-scanner wayland_scanner)
+      endif()
       # Check the variable is set, otherwise an empty command will attempt to be executed.
       if(NOT WAYLAND_SCANNER)
