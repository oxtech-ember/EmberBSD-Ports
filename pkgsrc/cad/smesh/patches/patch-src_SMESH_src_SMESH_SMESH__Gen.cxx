$NetBSD$

C++17 removed dynamic exception specifications. Let mesh exceptions propagate.
Origin: EmberBSD (AI-assisted).

--- src/SMESH/src/SMESH/SMESH_Gen.cxx.orig
+++ src/SMESH/src/SMESH/SMESH_Gen.cxx
@@ -155,5 +155,4 @@
 SMESH_Mesh* SMESH_Gen::CreateMesh(bool theIsEmbeddedMode)
 {
-  Unexpect aCatch(SalomeException);

   // create a new SMESH_mesh object
@@ -177,5 +176,4 @@
 SMESH_ParallelMesh* SMESH_Gen::CreateParallelMesh(bool theIsEmbeddedMode)
 {
-  Unexpect aCatch(SalomeException);

   // create a new SMESH_mesh object
