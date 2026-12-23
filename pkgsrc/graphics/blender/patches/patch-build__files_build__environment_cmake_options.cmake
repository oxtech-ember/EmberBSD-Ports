$NetBSD$

Keep the AArch64 package runnable on ARMv8-A systems.

--- build_files/build_environment/cmake/options.cmake.orig
+++ build_files/build_environment/cmake/options.cmake
@@ -251,6 +251,6 @@
     # Target ARMv8.2-A with dot product and half float.
     if(BLENDER_PLATFORM_ARM)
-      set(PLATFORM_CFLAGS "${PLATFORM_CFLAGS} -march=armv8.2-a+dotprod+fp16+lse")
-      set(PLATFORM_CXXFLAGS "${PLATFORM_CXXFLAGS} -fPIC -march=armv8.2-a+dotprod+fp16+lse")
+      set(PLATFORM_CFLAGS "${PLATFORM_CFLAGS} -march=armv8-a")
+      set(PLATFORM_CXXFLAGS "${PLATFORM_CXXFLAGS} -fPIC -march=armv8-a")
     endif()
   endif()
