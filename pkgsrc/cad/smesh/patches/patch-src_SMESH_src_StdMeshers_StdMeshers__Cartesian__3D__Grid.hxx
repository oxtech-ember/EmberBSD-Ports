$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_Cartesian_3D_Grid.hxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Cartesian_3D_Grid.hxx
@@ -75,5 +75,5 @@
 #include <BRep_Builder.hxx>
 #include <BRep_Tool.hxx>
-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>
 #include <Bnd_Box.hxx>
 #include <ElSLib.hxx>
