$NetBSD$

The OCCT map header now declares its iterator type.

--- src/SMESH/src/Controls/SMESH_Controls.cxx.orig
+++ src/SMESH/src/Controls/SMESH_Controls.cxx
@@ -50,5 +50,4 @@
 #include <Precision.hxx>
 #include <ShapeAnalysis_Surface.hxx>
-#include <TColStd_MapIteratorOfMapOfInteger.hxx>
 #include <TColStd_MapOfInteger.hxx>
 #include <TColStd_SequenceOfAsciiString.hxx>
