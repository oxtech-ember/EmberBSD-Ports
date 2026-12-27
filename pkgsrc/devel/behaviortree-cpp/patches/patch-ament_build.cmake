$NetBSD$

Export the shared TinyXML2 dependency.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- cmake/ament_build.cmake
+++ cmake/ament_build.cmake
@@ -15,3 +15,4 @@
 
 ament_export_dependencies(ament_index_cpp)
+ament_export_dependencies(TinyXML2)
 if(NOT USE_VENDORED_JSON)
