$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/SMESHUtils/SMESH_Offset.cxx.orig
+++ src/SMESH/src/SMESHUtils/SMESH_Offset.cxx
@@ -32,5 +32,5 @@
 #include <Basics_OCCTVersion.hxx>

-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>
 #include <NCollection_Map.hxx>
 #include <gp_Lin.hxx>
