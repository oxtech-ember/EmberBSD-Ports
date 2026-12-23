$NetBSD$

The OCCT map header now declares its iterator type.

--- src/SMESH/src/StdMeshers/StdMeshers_CartesianParameters3D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_CartesianParameters3D.cxx
@@ -45,5 +45,4 @@
 #include <TopExp_Explorer.hxx>
 #include <TopLoc_Location.hxx>
-#include <TopTools_MapIteratorOfMapOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
 #include <TopoDS.hxx>
