$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/SMESH/SMESH_Mesh.cxx.orig
+++ src/SMESH/src/SMESH/SMESH_Mesh.cxx
@@ -68,5 +68,4 @@
 #include <TopExp.hxx>
 #include <TopExp_Explorer.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopTools_ListOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
