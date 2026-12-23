$NetBSD$

Use OCCT 8 Bnd_B2d and Bnd_B3d aliases from their template headers.
Remove the obsolete TopTools iterator header, now included by TopTools_ListOfShape.

--- src/SMESH/src/SMESH/SMESH_ProxyMesh.cxx.orig
+++ src/SMESH/src/SMESH/SMESH_ProxyMesh.cxx
@@ -29,5 +29,4 @@
 #include "SMESH_MesherHelper.hxx"

-#include <TopTools_ListIteratorOfListOfShape.hxx>
 #include <TopExp.hxx>
 #include <TopTools_IndexedMapOfShape.hxx>
