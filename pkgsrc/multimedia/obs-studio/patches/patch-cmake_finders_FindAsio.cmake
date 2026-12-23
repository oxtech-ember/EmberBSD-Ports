$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindAsio.cmake.orig
+++ cmake/finders/FindAsio.cmake
@@ -72,5 +72,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Asio_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Asio_ERROR_REASON "Ensure Asio library is available in local include paths.")
 endif()
