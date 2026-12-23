$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_Hexa_3D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Hexa_3D.cxx
@@ -45,5 +45,5 @@

 #include <BRep_Tool.hxx>
-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>
 #include <TopExp.hxx>
 #include <TopExp_Explorer.hxx>
