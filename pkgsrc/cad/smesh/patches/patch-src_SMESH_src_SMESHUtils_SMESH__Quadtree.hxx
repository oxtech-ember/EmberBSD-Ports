$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/SMESHUtils/SMESH_Quadtree.hxx.orig
+++ src/SMESH/src/SMESHUtils/SMESH_Quadtree.hxx
@@ -30,5 +30,5 @@
 #include "SMESH_Utils.hxx"
 #include "SMESH_Tree.hxx"
-#include <Bnd_B2d.hxx>
+#include <Bnd_B2.hxx>

 /*!
