$NetBSD$

Give the C API named enum types and a declaration for bool.

--- mdal/api/mdal.h.orig
+++ mdal/api/mdal.h
@@ -33,5 +33,7 @@
 #endif
 
-#ifdef __cplusplus
+#ifndef __cplusplus
+#include <stdbool.h>
+#else
 extern "C" {
 #endif
@@ -40,5 +42,5 @@
  * Statuses
  */
-enum MDAL_Status
+typedef enum MDAL_Status
 {
   None,
@@ -62,10 +64,10 @@
   Warn_NodeNotUnique,
   Warn_MultipleMeshesInFile
-};
+} MDAL_Status;
 
 /**
  * Log levels
  */
-enum MDAL_LogLevel
+typedef enum MDAL_LogLevel
 {
   Error,
@@ -73,10 +75,10 @@
   Info,
   Debug
-};
+} MDAL_LogLevel;
 
 /**
  * Specifies where the data is defined
  */
-enum MDAL_DataLocation
+typedef enum MDAL_DataLocation
 {
   //! Unknown/Invalid location
@@ -90,5 +92,5 @@
   //! Data is defined on edges of 1D mesh \since MDAL 0.6.0
   DataOnEdges
-};
+} MDAL_DataLocation;
 
 typedef void *MDAL_MeshH;
@@ -776,5 +778,5 @@
  * Data type to be returned by MDAL_D_data
  */
-enum MDAL_DataType
+typedef enum MDAL_DataType
 {
   SCALAR_DOUBLE = 0, //!< Double value for scalar datasets (DataOnVertices or DataOnFaces or DataOnEdges)
@@ -786,5 +788,5 @@
   SCALAR_VOLUMES_DOUBLE, //!< Double scalar values for volumes in 3D Stacked Meshes (DataOnVolumes)
   VECTOR_2D_VOLUMES_DOUBLE, //!< Double, double value for volumes in 3D Stacked Meshes (DataOnVolumes)
-};
+} MDAL_DataType;
 
 /**
