$NetBSD$

Include the OCCT indexed map declaration directly.

--- src/SMESH/src/Controls/SMESH_ControlsClassifier.cxx.orig
+++ src/SMESH/src/Controls/SMESH_ControlsClassifier.cxx
@@ -33,4 +33,5 @@
 #include <TopoDS.hxx>
 #include <TopExp.hxx>
+#include <TopTools_IndexedMapOfShape.hxx>
 #include <GeomAPI_ProjectPointOnSurf.hxx>
 #include <GeomAPI_ProjectPointOnCurve.hxx>
