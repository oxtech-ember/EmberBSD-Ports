$NetBSD$

Use the UUID package includes. NetBSD supplies memory statistics through sysctl.

--- libobs/cmake/os-freebsd.cmake.orig
+++ libobs/cmake/os-freebsd.cmake
@@ -4,5 +4,7 @@
 find_package(XCB REQUIRED XCB OPTIONAL_COMPONENTS XINPUT)
 find_package(Gio)
-find_package(Sysinfo REQUIRED)
+if(NOT OS_NETBSD)
+  find_package(Sysinfo REQUIRED)
+endif()

 set(CMAKE_M_LIBS "")
@@ -11,5 +13,5 @@
 check_c_source_compiles("${LIBM_TEST_SOURCE}" HAVE_MATH_IN_STD_LIB)

-set(CMAKE_REQUIRED_INCLUDES "/usr/local/include")
+get_target_property(CMAKE_REQUIRED_INCLUDES LibUUID::LibUUID INTERFACE_INCLUDE_DIRECTORIES)
 set(UUID_TEST_SOURCE "#include<uuid/uuid.h>\nint main(){return 0;}")
 check_c_source_compiles("${UUID_TEST_SOURCE}" HAVE_UUID_HEADER)
@@ -46,5 +48,5 @@
     XCB::XCB
     LibUUID::LibUUID
-    Sysinfo::Sysinfo
+    $<$<NOT:$<BOOL:${OS_NETBSD}>>:Sysinfo::Sysinfo>
     ${CMAKE_DL_LIBS}
     $<$<NOT:$<BOOL:${HAVE_MATH_IN_STD_LIB}>>:m>
