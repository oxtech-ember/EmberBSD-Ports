$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/Controls/SMESH_ControlsDef.hxx.orig
+++ src/SMESH/src/Controls/SMESH_ControlsDef.hxx
@@ -29,5 +29,5 @@
 #include "SMESH_ControlsClassifier.hxx"

-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>
 #include <GeomAPI_ProjectPointOnCurve.hxx>
 #include <GeomAPI_ProjectPointOnSurf.hxx>
