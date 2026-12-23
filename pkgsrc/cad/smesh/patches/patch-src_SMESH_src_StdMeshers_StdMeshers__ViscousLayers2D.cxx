$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_ViscousLayers2D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_ViscousLayers2D.cxx
@@ -52,6 +52,6 @@
 #include <BRepAdaptor_Curve2d.hxx>
 #include <BRep_Tool.hxx>
-#include <Bnd_B2d.hxx>
-#include <Bnd_B3d.hxx>
+#include <Bnd_B2.hxx>
+#include <Bnd_B3.hxx>
 #include <ElCLib.hxx>
 #include <GCPnts_AbscissaPoint.hxx>
@@ -74,5 +74,4 @@
 #include <TopTools_IndexedDataMapOfShapeListOfShape.hxx>
 #include <TopTools_IndexedMapOfShape.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopTools_ListOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
