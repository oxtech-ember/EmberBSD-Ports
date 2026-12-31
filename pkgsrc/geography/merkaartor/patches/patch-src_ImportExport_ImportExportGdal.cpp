--- src/ImportExport/ImportExportGdal.cpp.orig
+++ src/ImportExport/ImportExportGdal.cpp
@@ -337,7 +337,10 @@
     qDebug(lc_importExportGdal) << "Layers #" << poDS->GetLayerCount();
     OGRLayer  *poLayer = poDS->GetLayer(0);
 
-    OGRSpatialReference * theSrs = poLayer->GetSpatialRef(); // Note: Contrary to other OGR objects, the spatial ref must NOT be released by our code!
+    // This borrowed layer reference must not be released. Keep a stack replacement
+    // alive through creation of the coordinate transformation for the OSGB workaround.
+    OGRSpatialReference the27700Srs;
+    const OGRSpatialReference * theSrs = poLayer->GetSpatialRef();
     toWGS84 = NULL;
 
     if (theSrs) {
@@ -346,18 +349,13 @@
         QString gcs = theSrs->GetAttrValue("GEOGCS");
         if (gcs == "GCS_OSGB_1936" || gcs == "OSGB 1936") {
             qDebug(lc_importExportGdal) << "GDAL: substituting GCS_OSGB_1936 with EPSG:27700";
-            OGRSpatialReference * the27700Srs = new OGRSpatialReference();
-            if ((ogrError = the27700Srs->importFromEPSG(27700)) != OGRERR_NONE) {
+            if ((ogrError = the27700Srs.importFromEPSG(27700)) != OGRERR_NONE) {
                 qDebug("GDAL: couldn't initialise EPSG:27700: %d: %s", ogrError, CPLGetLastErrorMsg());
-                the27700Srs->Release();
             } else {
-                theSrs->Release();
-                theSrs = the27700Srs;
-            }
-        }
-    }
-
-    theSrs = poLayer->GetSpatialRef();
+                theSrs = &the27700Srs;
+            }
+        }
+    }
     toWGS84 = OGRCreateCoordinateTransformation(theSrs, &wgs84srs);
     if (!toWGS84)
         return false;
@@ -390,7 +388,7 @@
                 Feature* F = parseGeometry(aLayer, poGeometry);
                 if (F) {
                     for (int i=0; i<poFeature->GetFieldCount(); ++i) {
-                        OGRFieldDefn  *fd = poFeature->GetFieldDefnRef(i);
+                        const OGRFieldDefn  *fd = poFeature->GetFieldDefnRef(i);
                         QString k = QString::fromUtf8(fd->GetNameRef());
                         if (k == "osm_id") {
                             F->setId(IFeature::FId(F->getType(), (qint64)poFeature->GetFieldAsDouble(i)));
