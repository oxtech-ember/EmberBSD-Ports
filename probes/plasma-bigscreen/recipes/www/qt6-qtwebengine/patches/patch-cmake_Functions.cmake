$NetBSD: patch-cmake_Functions.cmake,v 1.3 2026/05/13 05:31:25 adam Exp $

* Based on OpenBSD's qt6-qtwebengine patches, and
  pkgsrc's qt5-qtwebengine patches

--- cmake/Functions.cmake.orig
+++ cmake/Functions.cmake
@@ -106,7 +106,7 @@
     set_property(TARGET ${cmakeTarget} APPEND PROPERTY STATIC_LIBRARY_OPTIONS
         "$<$<CONFIG:${config}>:@${objects_rsp}>"
     )
-    if(LINUX OR ANDROID OR OHOS)
+    if(UNIX OR ANDROID OR OHOS)
          get_gn_arch(cpu ${TEST_architecture_arch})
 
          #QTBUG-145054#
