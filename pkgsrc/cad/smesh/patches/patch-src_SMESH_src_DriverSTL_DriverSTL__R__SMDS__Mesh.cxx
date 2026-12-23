$NetBSD$

Use OCCT 8 exception constructors instead of removed static Raise methods.

--- src/SMESH/src/DriverSTL/DriverSTL_R_SMDS_Mesh.cxx.orig
+++ src/SMESH/src/DriverSTL/DriverSTL_R_SMDS_Mesh.cxx
@@ -322,5 +322,5 @@
       // Commented to allow reading small files (ex: 1 face)
       /*|| (filesize < STL_MIN_FILE_SIZE)*/) {
-    Standard_NoMoreObject::Raise("DriverSTL_R_SMDS_MESH::readBinary (wrong file size)");
+    throw Standard_NoMoreObject("DriverSTL_R_SMDS_MESH::readBinary (wrong file size)");
   }

