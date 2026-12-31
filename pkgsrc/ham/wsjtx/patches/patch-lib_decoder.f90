$NetBSD$

Keep sequential decoding valid when the compiler has no OpenMP runtime.
The OpenMP sentinel forms retain the threaded behavior when OpenMP is enabled.

--- lib/decoder.f90.orig
+++ lib/decoder.f90
@@ -256,1 +256,2 @@
-           numcores=omp_get_num_procs()
+           numcores=1
+!$         numcores=omp_get_num_procs()
@@ -281,2 +282,2 @@
-           call omp_set_dynamic(.false.)
-           call omp_set_nested(.true.)
+!$         call omp_set_dynamic(.false.)
+!$         call omp_set_nested(.true.)
@@ -1322,1 +1322,1 @@
-  call omp_set_dynamic(.true.)
+!$ call omp_set_dynamic(.true.)
