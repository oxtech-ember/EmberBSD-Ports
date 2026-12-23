$NetBSD$

Select the target platform before loading host defaults.

--- cmake/common/osconfig.cmake.orig
+++ cmake/common/osconfig.cmake
@@ -3,5 +3,9 @@
 include_guard(GLOBAL)

-if(CMAKE_HOST_SYSTEM_NAME STREQUAL "Windows")
+if(CMAKE_SYSTEM_NAME STREQUAL "NetBSD")
+  set(CMAKE_CXX_EXTENSIONS FALSE)
+  list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake/linux")
+  set(OS_NETBSD TRUE)
+elseif(CMAKE_HOST_SYSTEM_NAME STREQUAL "Windows")
   set(CMAKE_C_EXTENSIONS FALSE)
   set(CMAKE_CXX_EXTENSIONS FALSE)
