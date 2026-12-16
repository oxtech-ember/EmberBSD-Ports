# $NetBSD$

Keep patch backups out of the installed headers. Install the license in the package data directory.

--- cmake/tmc-install.cmake.orig
+++ cmake/tmc-install.cmake
@@ -16,10 +16,11 @@
 install(DIRECTORY include/
   DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
   COMPONENT TooManyCooks_Development
+  PATTERN "*.orig" EXCLUDE
 )
 
 install(FILES LICENSE
-  DESTINATION licenses
+  DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/toomanycooks
   COMPONENT TooManyCooks_Development
 )
 
