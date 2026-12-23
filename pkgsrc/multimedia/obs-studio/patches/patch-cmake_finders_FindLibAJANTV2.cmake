$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindLibAJANTV2.cmake.orig
+++ cmake/finders/FindLibAJANTV2.cmake
@@ -108,5 +108,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(LibAJANTV2_ERROR_REASON "Ensure obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(LibAJANTV2_ERROR_REASON "Ensure ajantv2 static libraries are available in local library paths.")
 endif()
