$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/Controls/SMESH_ControlsClassifier.hxx.orig
+++ src/SMESH/src/Controls/SMESH_ControlsClassifier.hxx
@@ -27,5 +27,5 @@

 #include <TopoDS_Shape.hxx>
-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>

 class BRepClass3d_SolidClassifier;
