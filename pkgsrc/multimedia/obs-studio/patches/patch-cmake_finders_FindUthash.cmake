$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindUthash.cmake.orig
+++ cmake/finders/FindUthash.cmake
@@ -59,5 +59,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Uthash_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Uthash_ERROR_REASON "Ensure uthash library is available in local include paths.")
 endif()
