$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- shared/obs-scripting/cmake/python.cmake.orig
+++ shared/obs-scripting/cmake/python.cmake
@@ -6,5 +6,5 @@
   if(OS_WINDOWS)
     find_package(Python 3.8...<3.11 REQUIRED Interpreter Development)
-  elseif(OS_LINUX OR OS_FREEBSD OR OS_OPENBSD)
+  elseif(OS_LINUX OR OS_FREEBSD OR OS_OPENBSD OR OS_NETBSD)
     find_package(Python 3.8 REQUIRED Interpreter Development)
   else()
@@ -47,5 +47,5 @@
   )

-  target_link_libraries(obs-scripting PRIVATE $<$<PLATFORM_ID:Linux,FreeBSD,OpenBSD>:Python::Python>)
+  target_link_libraries(obs-scripting PRIVATE $<$<PLATFORM_ID:Linux,FreeBSD,OpenBSD,NetBSD>:Python::Python>)

   target_link_options(obs-scripting PRIVATE $<$<PLATFORM_ID:Darwin>:LINKER:-undefined,dynamic_lookup>)
