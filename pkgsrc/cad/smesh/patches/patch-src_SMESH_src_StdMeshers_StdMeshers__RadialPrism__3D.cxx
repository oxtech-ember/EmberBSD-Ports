$NetBSD$

Include OCCT data-map declarations from their owning headers.

--- src/SMESH/src/StdMeshers/StdMeshers_RadialPrism_3D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_RadialPrism_3D.cxx
@@ -49,5 +49,4 @@
 #include <BRep_Tool.hxx>
 #include <TopExp_Explorer.hxx>
-#include <TopTools_DataMapIteratorOfDataMapOfShapeShape.hxx>
 #include <TopTools_MapOfShape.hxx>
 #include <TopoDS.hxx>
