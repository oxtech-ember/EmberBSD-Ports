$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_Import_1D2D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Import_1D2D.cxx
@@ -53,5 +53,5 @@
 #include <BRep_Builder.hxx>
 #include <BRep_Tool.hxx>
-#include <Bnd_B2d.hxx>
+#include <Bnd_B2.hxx>
 #include <Bnd_Box.hxx>
 #include <GeomAPI_ProjectPointOnSurf.hxx>
