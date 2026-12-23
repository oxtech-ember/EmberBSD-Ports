$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindLuajit.cmake.orig
+++ cmake/finders/FindLuajit.cmake
@@ -56,5 +56,5 @@
       set_property(TARGET Luajit::Luajit PROPERTY IMPORTED_SONAME "${_output}")
     endif()
-  elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+  elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
     execute_process(
       COMMAND sh -c "objdump -p '${Luajit_LIBRARY}' | grep SONAME"
@@ -103,5 +103,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Luajit_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Luajit_ERROR_REASON "Ensure that LuaJIT is installed on the system.")
 endif()
