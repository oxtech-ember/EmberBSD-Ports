$NetBSD$

--- ogr/ogrsf_frmts/shape/shp_vsi.cpp.orig
+++ ogr/ogrsf_frmts/shape/shp_vsi.cpp
@@ -17,7 +17,7 @@
 #include "cpl_vsi_error.h"
 #include <limits.h>
 
-#include "shapefil_private.h"
+#include "shapefil.h"
 
 typedef struct
 {
@@ -38,8 +38,8 @@
 {
     OGRSHPDBFFile *pFile;
     VSILFILE *fp = VSIFOpenExL(pszFilename, pszAccess, TRUE);
-    if (fp == SHPLIB_NULLPTR)
-        return SHPLIB_NULLPTR;
+    if (fp == nullptr)
+        return nullptr;
     pFile = static_cast<OGRSHPDBFFile *>(CPLCalloc(1, sizeof(OGRSHPDBFFile)));
     pFile->fp = fp;
     pFile->pszFilename = CPLStrdup(pszFilename);
@@ -213,7 +213,7 @@
 
     psHooks->Error = VSI_SHP_Error;
     psHooks->Atof = CPLAtof;
-    psHooks->pvUserData = SHPLIB_NULLPTR;
+    psHooks->pvUserData = nullptr;
 }
 
 #ifndef SHP_VSI_ONLY_SETUP_HOOKS
