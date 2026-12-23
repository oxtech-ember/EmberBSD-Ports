$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.
OCCT 8 removed this unused compatibility header and static exception Raise methods.

--- src/Geom/src/GEOMUtils/GEOMUtils.cxx.orig
+++ src/Geom/src/GEOMUtils/GEOMUtils.cxx
@@ -21,6 +21,4 @@
 //

-#include <Standard_Stream.hxx>
-
 #include <GEOMUtils.hxx>

@@ -63,5 +61,4 @@
 #include <TopTools_MapOfShape.hxx>
 #include <TopTools_ListOfShape.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopTools_Array1OfShape.hxx>

@@ -296,8 +293,8 @@
 {
   if (theShape.IsNull())
-    Standard_NullObject::Raise("Null shape is given for a vector");
+    throw Standard_NullObject("Null shape is given for a vector");

   if (theShape.ShapeType() != TopAbs_EDGE)
-    Standard_TypeMismatch::Raise("Invalid shape is given, must be a vector or an edge");
+    throw Standard_TypeMismatch("Invalid shape is given, must be a vector or an edge");

   TopoDS_Edge anE = TopoDS::Edge(theShape);
@@ -307,9 +304,9 @@

   if (V1.IsNull() || V2.IsNull())
-    Standard_NullObject::Raise("Invalid edge is given, it must have two points");
+    throw Standard_NullObject("Invalid edge is given, it must have two points");

   gp_Vec aV (BRep_Tool::Pnt(V1), BRep_Tool::Pnt(V2));
   if (aV.Magnitude() < gp::Resolution()) {
-    Standard_ConstructionError::Raise("Vector of zero length is given");
+    throw Standard_ConstructionError("Vector of zero length is given");
   }

@@ -639,5 +636,5 @@

   if (nbEdges == 0)
-    Standard_NullObject::Raise("Given shape contains no edges");
+    throw Standard_NullObject("Given shape contains no edges");

   mapShape.Clear();
@@ -653,5 +650,5 @@
       BRepExtrema_DistShapeShape aDistTool (thePoint, anEdges(ind));
       if (!aDistTool.IsDone())
-        Standard_ConstructionError::Raise("Cannot find a distance from the given point to one of edges");
+        throw Standard_ConstructionError("Cannot find a distance from the given point to one of edges");

       aDistances(ind) = aDistTool.Value();
@@ -676,8 +673,8 @@
   }
   if (nbFound > 1) {
-    Standard_ConstructionError::Raise("Multiple edges near the given point are found");
+    throw Standard_ConstructionError("Multiple edges near the given point are found");
   }
   else if (nbFound == 0) {
-    Standard_ConstructionError::Raise("There are no edges near the given point");
+    throw Standard_ConstructionError("There are no edges near the given point");
   }
   else {
@@ -796,5 +793,5 @@
 {
   if (theFace.IsNull() || theFace.ShapeType() != TopAbs_FACE)
-    Standard_TypeMismatch::Raise
+    throw Standard_TypeMismatch
       ("Projection aborted : the target shape is not a face");

@@ -809,8 +806,8 @@
   proj.Perform(thePoint);
   if (!proj.IsDone())
-    StdFail_NotDone::Raise("Projection aborted : the algorithm failed");
+    throw StdFail_NotDone("Projection aborted : the algorithm failed");
   int nbPoints = proj.NbPoints();
   if (nbPoints < 1)
-    Standard_ConstructionError::Raise("Projection aborted : No solution found");
+    throw Standard_ConstructionError("Projection aborted : No solution found");
   proj.LowerDistanceParameters(theU, theV);
   gp_Pnt2d aProjPnt (theU, theV);
@@ -838,5 +835,5 @@
     }
     if (!isSol) {
-      Standard_ConstructionError::Raise("Projection aborted : No solution found");
+      throw Standard_ConstructionError("Projection aborted : No solution found");
     }
   }
@@ -858,5 +855,5 @@

   if (theFace.IsNull() || theFace.ShapeType() != TopAbs_FACE)
-    Standard_TypeMismatch::Raise
+    throw Standard_TypeMismatch
       ("Projection aborted : the target shape is not a face");

