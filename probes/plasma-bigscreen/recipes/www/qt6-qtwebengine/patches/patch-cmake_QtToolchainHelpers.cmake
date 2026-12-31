$NetBSD: patch-cmake_QtToolchainHelpers.cmake,v 1.2 2026/04/30 06:39:34 adam Exp $

add OPENBSD, NETBSD
is_gcc valid for all UNIX types

Pass the target OS explicitly when the build machine runs another OS.

--- cmake/QtToolchainHelpers.cmake.orig
+++ cmake/QtToolchainHelpers.cmake
@@ -91,6 +91,10 @@
         set(${result} "win" PARENT_SCOPE)
     elseif(LINUX)
         set(${result} "linux" PARENT_SCOPE)
+    elseif(OPENBSD)
+        set(${result} "openbsd" PARENT_SCOPE)
+    elseif(NETBSD)
+        set(${result} "netbsd" PARENT_SCOPE)
     elseif(MACOS)
         set(${result} "mac" PARENT_SCOPE)
     elseif(IOS)
@@ -404,7 +408,7 @@
     extend_gn_list(gnArgArg ARGS is_clang CONDITION CLANG)
     extend_gn_list(gnArgArg ARGS is_mingw CONDITION MINGW)
     extend_gn_list(gnArgArg ARGS is_msvc CONDITION MSVC)
-    extend_gn_list(gnArgArg ARGS is_gcc CONDITION LINUX AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
+    extend_gn_list(gnArgArg ARGS is_gcc CONDITION UNIX AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
 
     if(CLANG)
         get_clang_runtime_path_version(clang_runtime_path_version)
@@ -480,7 +484,7 @@
         list(APPEND gnArgArg libclang_path="${QWELibClang_LIBRARY_DIR}")
 
         #TODO: This is Linux specific for now.
-        if(LINUX)
+        if(UNIX)
             list(APPEND gnArgArg clang_resource_dir="${QWELibClang_RESOURCE_PATH}")
         endif()
     endif()
@@ -502,7 +506,7 @@
         )
     endif()
     get_gn_arch(cpu ${TEST_architecture_arch})
-    if(LINUX AND CMAKE_CROSSCOMPILING AND cpu STREQUAL "arm")
+    if(UNIX AND CMAKE_CROSSCOMPILING AND cpu STREQUAL "arm")
 
         extend_gn_list_cflag(gnArgArg
             ARG arm_tune
@@ -611,14 +615,16 @@
         endif()
         unset(host_cpu)
         unset(target_cpu)
-    elseif(LINUX)
+    elseif(UNIX)
         get_gn_arch(cpu ${TEST_architecture_arch})
         list(APPEND gnArgArg
             custom_toolchain="${buildDir}/target_toolchain:target"
             host_toolchain="${buildDir}/host_toolchain:host"
         )
         if(CMAKE_CROSSCOMPILING)
-            list(APPEND gnArgArg
+            get_gn_os(target_platform)
+            list(APPEND gnArgArg
+                target_os="${target_platform}"
                 v8_snapshot_toolchain="${buildDir}/v8_toolchain:v8"
                 target_cpu="${cpu}"
             )
