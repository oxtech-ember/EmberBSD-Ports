$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindSIMDe.cmake.orig
+++ cmake/finders/FindSIMDe.cmake
@@ -71,5 +71,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(SIMDe_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(SIMDe_ERROR_REASON "Ensure SIMD Everywhere is available in local library paths.")
 endif()
