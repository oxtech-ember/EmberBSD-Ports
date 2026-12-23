$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_Propagation.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Propagation.cxx
@@ -37,5 +37,4 @@

 #include <BRepTools_WireExplorer.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
 #include <TopoDS.hxx>
