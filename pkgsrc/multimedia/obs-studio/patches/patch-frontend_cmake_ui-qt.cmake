$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- frontend/cmake/ui-qt.cmake.orig
+++ frontend/cmake/ui-qt.cmake
@@ -1,5 +1,5 @@
 find_package(Qt6 REQUIRED Widgets Network Svg Xml)

-if(OS_LINUX OR OS_FREEBSD OR OS_OPENBSD)
+if(OS_LINUX OR OS_FREEBSD OR OS_OPENBSD OR OS_NETBSD)
   find_package(Qt6 REQUIRED Gui DBus)
 endif()
