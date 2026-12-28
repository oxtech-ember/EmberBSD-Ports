--- src/libdbcppp/cmake/libdbcpppConfig.cmake.orig
+++ src/libdbcppp/cmake/libdbcpppConfig.cmake
@@ -1 +1,3 @@
+include(CMakeFindDependencyMacro)
+find_dependency(Boost)
 include("${CMAKE_CURRENT_LIST_DIR}/libdbcpppTargets.cmake")