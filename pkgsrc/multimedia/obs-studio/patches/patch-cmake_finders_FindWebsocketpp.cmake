$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindWebsocketpp.cmake.orig
+++ cmake/finders/FindWebsocketpp.cmake
@@ -65,5 +65,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Websocketpp_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Websocketpp_ERROR_REASON "Ensure WebSocket++ library is available in local include paths.")
 endif()
