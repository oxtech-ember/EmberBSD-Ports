$NetBSD$

Find the installed C++ bindings of lib3mf 2.
Origin: EmberBSD (AI-assisted).

--- cmake/Modules/FindLib3MF.cmake.orig
+++ cmake/Modules/FindLib3MF.cmake
@@ -35,4 +35,7 @@
   set(LIB3MF_API_2)
   set(LIB3MF_LIB "3mf")
+  find_path(LIB3MF_CPP_INCLUDE_DIR lib3mf_implicit.hpp
+    HINTS ${LIB3MF_INCLUDE_DIRS} PATH_SUFFIXES Bindings/Cpp REQUIRED)
+  list(APPEND LIB3MF_INCLUDE_DIRS "${LIB3MF_CPP_INCLUDE_DIR}")
   add_definitions(-DLIB3MF_API_2)
 endif()
