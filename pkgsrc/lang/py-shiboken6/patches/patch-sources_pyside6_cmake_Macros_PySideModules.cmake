$NetBSD$

Select the Unix parser and the target ABI instead of host SDK headers.
Origin: EmberBSD (AI-assisted).

--- sources/pyside6/cmake/Macros/PySideModules.cmake.orig
+++ sources/pyside6/cmake/Macros/PySideModules.cmake
@@ -348,5 +348,12 @@
     # libclang itself.
     if (CMAKE_CROSSCOMPILING)
-        list(APPEND shiboken_command "--platform=${CMAKE_SYSTEM_NAME}"
+        set(shiboken_platform "${CMAKE_SYSTEM_NAME}")
+        if(CMAKE_SYSTEM_NAME STREQUAL "NetBSD")
+            set(shiboken_platform unix)
+            list(APPEND shiboken_command
+                 "--clang-option=--target=${QFP_NETBSD_TARGET}"
+                 "--clang-option=--sysroot=${QFP_NETBSD_SYSROOT}")
+        endif()
+        list(APPEND shiboken_command "--platform=${shiboken_platform}"
                                      "--arch=${CMAKE_SYSTEM_PROCESSOR}"
                                      "--compiler-path=${CMAKE_CXX_COMPILER}")
