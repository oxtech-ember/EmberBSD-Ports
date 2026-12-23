$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.
Use OCCT 8 exception type reporting.

--- src/SMESH/src/SMESH/SMESH_subMesh.cxx.orig
+++ src/SMESH/src/SMESH/SMESH_subMesh.cxx
@@ -48,5 +48,4 @@
 #include <TopExp_Explorer.hxx>
 #include <TopTools_IndexedMapOfShape.hxx>
-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopTools_ListOfShape.hxx>
 #include <TopoDS.hxx>
@@ -1606,5 +1605,5 @@
           if ( !_computeError ) _computeError = SMESH_ComputeError::New();
           _computeError->myName    = COMPERR_OCC_EXCEPTION;
-          _computeError->myComment += ex.DynamicType()->Name();
+          _computeError->myComment += ex.ExceptionType();
           if ( ex.GetMessageString() && strlen( ex.GetMessageString() )) {
             _computeError->myComment += ": ";
