$NetBSD$

Include the OCCT template definition used by SMESH mesh box algorithms.

--- src/SMESH/src/SMESHUtils/SMESH_MeshAlgos.hxx.orig
+++ src/SMESH/src/SMESHUtils/SMESH_MeshAlgos.hxx
@@ -43,5 +43,5 @@
 #include <vector>

-class Bnd_B3d;
+#include <Bnd_B3.hxx>
 class gp_Ax1;
 class SMDS_Mesh;
