$NetBSD$

The source include is relative to the WSJT-X source root. The leading slash
made Flang look for a nonexistent host-root path during cross compilation.

--- lib/ft8var/encode174_91var.f90.orig
+++ lib/ft8var/encode174_91var.f90
@@ -13,7 +13,7 @@
 integer*1 message77(77),message(K)
 integer*1 pchecks(M)
 integer*1, target :: i1MsgBytes(12)
-include '/lib/ft8/ldpc_174_91_c_generator.f90'
+include 'lib/ft8/ldpc_174_91_c_generator.f90'
 logical first
 data first/.true./
 save first,gen
--- lib/ft8var/osd174_91var.f90.orig
+++ lib/ft8var/osd174_91var.f90
@@ -17,1 +17,1 @@
-include '/lib/ft8/ldpc_174_91_c_generator.f90'
+include 'lib/ft8/ldpc_174_91_c_generator.f90'
