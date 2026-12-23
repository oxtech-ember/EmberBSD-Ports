$NetBSD$

The OCCT map header now declares its iterator type.
Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/SMESH/SMESH_MesherHelper.cxx.orig
+++ src/SMESH/src/SMESH/SMESH_MesherHelper.cxx
@@ -55,6 +55,4 @@
 #include <TopExp.hxx>
 #include <TopExp_Explorer.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
-#include <TopTools_MapIteratorOfMapOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
 #include <TopoDS.hxx>
