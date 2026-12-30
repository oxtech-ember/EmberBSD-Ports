$NetBSD$

--- cmake/macros.cmake
+++ cmake/macros.cmake
@@ -193,15 +193,15 @@
 #    INCLUDES header file directories
 #
 
-if(NOT TARGET GTest::gtest)
-    include (${PDAL_CMAKE_DIR}/gtest.cmake)
-endif()
-
 macro(PDAL_ADD_TEST _name)
 
     if (NOT WITH_TESTS)
         return()
     endif(NOT WITH_TESTS)
+
+    if(NOT TARGET GTest::gtest)
+        include (${PDAL_CMAKE_DIR}/gtest.cmake)
+    endif()
 
     set(options)
     set(oneValueArgs)
