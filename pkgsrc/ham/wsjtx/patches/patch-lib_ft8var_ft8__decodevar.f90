$NetBSD$

Treat the OpenMP module import as an OpenMP sentinel line so non-OpenMP
Flang builds do not require the unavailable omp_lib module.

--- lib/ft8var/ft8_decodevar.f90.orig
+++ lib/ft8var/ft8_decodevar.f90
@@ -30,1 +30,1 @@
-    use omp_lib
+    !$ use omp_lib
