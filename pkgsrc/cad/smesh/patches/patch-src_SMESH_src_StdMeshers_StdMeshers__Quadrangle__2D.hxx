$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_Quadrangle_2D.hxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Quadrangle_2D.hxx
@@ -35,5 +35,5 @@

 #include <TopoDS_Face.hxx>
-#include <Bnd_B2d.hxx>
+#include <Bnd_B2.hxx>

 class SMDS_MeshNode;
