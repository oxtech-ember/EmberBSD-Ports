$NetBSD$

Iterate over the const OCCT modified-shape list by const reference.

--- src/SMESH/src/StdMeshers/StdMeshers_Cartesian_VL.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Cartesian_VL.cxx
@@ -1050,5 +1050,5 @@
           // In boolean operations the shapes are modified or deleted
           const TopTools_ListOfShape& newGlueShapes = _solidCompound.Modified( ns );
-          for ( TopoDS_Shape& ngs : newGlueShapes )
+          for ( const TopoDS_Shape& ngs : newGlueShapes )
             if ( ngs.ShapeType() == ns.ShapeType() /*&& !ngs.Checked()*/  )
               subShapeList.push_back( ngs );
