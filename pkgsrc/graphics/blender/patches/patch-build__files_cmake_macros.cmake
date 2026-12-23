$NetBSD$

Use the ARMv8-A baseline for Blender's default AArch64 compiler SIMD flags.
ARMv8-A already includes NEON, which keeps SSE2NEON enabled without requiring
ARMv8.2 extensions.

--- build_files/cmake/macros.cmake.orig
+++ build_files/cmake/macros.cmake
@@ -658,5 +658,4 @@
     if((CMAKE_C_COMPILER_ID STREQUAL "GNU") OR (CMAKE_C_COMPILER_ID MATCHES "Clang"))
       if(UNIX AND NOT APPLE)
-        # Target ARMv8.2-A with dot product and half float.
-        set(${_simd_flags} "-march=armv8.2-a+dotprod+fp16+lse" PARENT_SCOPE)
+        set(${_simd_flags} "-march=armv8-a" PARENT_SCOPE)
       else()
         set(${_simd_flags} PARENT_SCOPE)
       endif()
