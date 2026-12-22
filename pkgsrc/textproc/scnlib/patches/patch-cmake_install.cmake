$NetBSD$

Do not install header backup files with the public headers.

--- cmake/install.cmake.orig
+++ cmake/install.cmake
@@ -21,6 +21,7 @@
             include/
         DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}"
         COMPONENT scnlib_Development
+        PATTERN "*.orig" EXCLUDE
 )
 
 install(EXPORT scn-targets
