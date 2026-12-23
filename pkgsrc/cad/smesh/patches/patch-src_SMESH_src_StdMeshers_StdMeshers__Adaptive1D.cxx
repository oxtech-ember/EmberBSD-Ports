$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.
Use the OCCT Bnd_B3 accessors and include the polygon array type directly.

--- src/SMESH/src/StdMeshers/StdMeshers_Adaptive1D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Adaptive1D.cxx
@@ -40,5 +40,6 @@
 #include <BRepMesh_IncrementalMesh.hxx>
 #include <BRep_Tool.hxx>
-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>
+#include <TColStd_Array1OfInteger.hxx>
 #include <Bnd_Box.hxx>
 #include <GCPnts_AbscissaPoint.hxx>
@@ -74,7 +75,7 @@
   struct BBox : public Bnd_B3d
   {
-    gp_XYZ Center() const { return gp_XYZ( myCenter[0], myCenter[1], myCenter[2] ); }
-    gp_XYZ HSize()  const { return gp_XYZ( myHSize[0],  myHSize[1],  myHSize[2]  ); }
-    double Size()   const { return 2 * myHSize[0]; }
+    gp_XYZ Center() const { const auto& c = Bnd_B3d::Center(); return gp_XYZ(c[0], c[1], c[2]); }
+    gp_XYZ HSize()  const { const auto& h = Bnd_B3d::HSize(); return gp_XYZ(h[0], h[1], h[2]); }
+    double Size()   const { return 2 * HSize().X(); }
   };
   //================================================================================
