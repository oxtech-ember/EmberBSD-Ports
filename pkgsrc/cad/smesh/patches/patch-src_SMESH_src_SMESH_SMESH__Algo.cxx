$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/SMESH/SMESH_Algo.cxx.orig
+++ src/SMESH/src/SMESH/SMESH_Algo.cxx
@@ -53,5 +53,4 @@
 #include <TopExp_Explorer.hxx>
 #include <TopLoc_Location.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopTools_ListOfShape.hxx>
 #include <TopoDS.hxx>
