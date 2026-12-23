$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/SMESHUtils/SMESH_FillHole.cxx.orig
+++ src/SMESH/src/SMESHUtils/SMESH_FillHole.cxx
@@ -38,5 +38,5 @@
 //#include <boost/container/flat_map.hpp>

-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>

 namespace
