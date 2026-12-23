$NetBSD$

The OCCT map header now declares its iterator type.
Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_ViscousLayers.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_ViscousLayers.cxx
@@ -67,6 +67,6 @@
 #include <BRepOffsetAPI_MakeOffsetShape.hxx>
 #include <BRep_Tool.hxx>
-#include <Bnd_B2d.hxx>
-#include <Bnd_B3d.hxx>
+#include <Bnd_B2.hxx>
+#include <Bnd_B3.hxx>
 #include <ElCLib.hxx>
 #include <GCPnts_AbscissaPoint.hxx>
@@ -89,5 +89,4 @@
 #include <TopTools_IndexedMapOfShape.hxx>
 #include <TopTools_ListOfShape.hxx>
-#include <TopTools_MapIteratorOfMapOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
 #include <TopoDS.hxx>
