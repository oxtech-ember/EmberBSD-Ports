$NetBSD$

The OCCT map header now declares its iterator type.
Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/StdMeshers/StdMeshers_CompositeHexa_3D.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_CompositeHexa_3D.cxx
@@ -45,10 +45,9 @@
 #include <BRepAdaptor_Surface.hxx>
 #include <BRep_Tool.hxx>
-#include <Bnd_B3d.hxx>
+#include <Bnd_B3.hxx>
 #include <Standard_ErrorHandler.hxx>
 #include <Standard_Failure.hxx>
 #include <TopExp_Explorer.hxx>
 #include <TopTools_IndexedMapOfShape.hxx>
-#include <TopTools_MapIteratorOfMapOfShape.hxx>
 #include <TopTools_MapOfShape.hxx>
 #include <TopTools_SequenceOfShape.hxx>
