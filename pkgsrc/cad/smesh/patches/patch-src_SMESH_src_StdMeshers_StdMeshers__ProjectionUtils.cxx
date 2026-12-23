$NetBSD$

Include OCCT data-map declarations from their owning headers.
Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.
Include the OCCT data map type directly.

--- src/SMESH/src/StdMeshers/StdMeshers_ProjectionUtils.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_ProjectionUtils.cxx
@@ -61,8 +61,6 @@
 #include <TopExp_Explorer.hxx>
 #include <TopTools_Array1OfShape.hxx>
-#include <TopTools_DataMapIteratorOfDataMapOfShapeListOfShape.hxx>
-#include <TopTools_DataMapIteratorOfDataMapOfShapeShape.hxx>
+#include <TopTools_DataMapOfShapeListOfShape.hxx>
 #include <TopTools_IndexedMapOfShape.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopTools_ListOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
