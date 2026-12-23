$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_Projection_1D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Projection_1D.cxx
@@ -49,5 +49,4 @@
 #include <TopoDS.hxx>
 #include <gp_Pnt.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>

 #include "utilities.h"
