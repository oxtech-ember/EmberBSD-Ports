$NetBSD$

Update OCCT bounding-box template includes in non-UTF-8 source files.

--- src/SMESH/src/SMESHUtils/SMESH_Octree.hxx.orig
+++ src/SMESH/src/SMESHUtils/SMESH_Octree.hxx
@@ -32,5 +32,5 @@
 #include "SMESH_Utils.hxx"
 #include "SMESH_Tree.hxx"
-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>

 //================================================================================
