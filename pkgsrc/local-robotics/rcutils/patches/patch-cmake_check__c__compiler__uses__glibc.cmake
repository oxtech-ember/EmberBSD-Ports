$NetBSD$

Test the C library and return the result, not its variable name.
NetBSD provides backtrace and the XSI strerror_r interface.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- cmake/check_c_compiler_uses_glibc.cmake.orig
+++ cmake/check_c_compiler_uses_glibc.cmake
@@ -21,16 +21,16 @@
   include(CheckCSourceCompiles)
 
   set(GLIBC_TEST_CODE [====[
-    #include <execinfo.h>
+    #include <stdlib.h>
+    #ifndef __GLIBC__
+    # error This C library is not glibc.
+    #endif
 
     int main() {
-      void * buffer[1];
-      int size = sizeof(buffer) / sizeof(void *);
-      backtrace(&buffer, size);
       return 0;
     }
   ]====])
 
   check_c_source_compiles("${GLIBC_TEST_CODE}" ${result_variable})
-  set(${result_variable} ${result_variable} PARENT_SCOPE)
+  set(${result_variable} "${${result_variable}}" PARENT_SCOPE)
 endfunction()
