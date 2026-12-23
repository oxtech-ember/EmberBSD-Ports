$NetBSD$

Include the OCCT numeric sequence type directly.

--- src/SMESH/src/StdMeshers/StdMeshers_Regular_1D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Regular_1D.cxx
@@ -65,4 +65,5 @@
 #include <TopoDS_Edge.hxx>
 #include <TopoDS_Vertex.hxx>
+#include <TColStd_SequenceOfReal.hxx>

 #include <string>
