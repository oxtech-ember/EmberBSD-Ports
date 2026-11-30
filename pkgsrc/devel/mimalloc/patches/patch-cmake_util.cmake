$NetBSD$

Determine the byte order from the target compiler without running a program.
Origin: EmberBSD (AI-assisted).

--- cmake/util.cmake.orig
+++ cmake/util.cmake
@@ -60,5 +60,7 @@
 
 function(check_big_endian outvar)
-  check_c_source_runs("int main(void) { const unsigned int n = 1; return *(const unsigned char*)&n; }" ${outvar})
+  include(TestBigEndian)
+  test_big_endian(target_is_big_endian)
+  set(${outvar} "${target_is_big_endian}" PARENT_SCOPE)
 endfunction()
 
