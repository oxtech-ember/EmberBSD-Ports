$NetBSD$

Allow a cross-built PyQGIS API to be prepared by the target QScintilla.

--- src/gui/codeeditors/qgscodeeditorpython.cpp.orig
+++ src/gui/codeeditors/qgscodeeditorpython.cpp
@@ -180,7 +180,10 @@
     if ( settings.value( u"pythonConsole/preloadAPI"_s, true ).toBool() )
     {
       mPapFile = QgsApplication::pkgDataPath() + u"/python/qsci_apis/PyQGIS.pap"_s;
-      apis->loadPrepared( mPapFile );
+      if ( !apis->loadPrepared( mPapFile ) && apis->load( QgsApplication::pkgDataPath() + u"/python/qsci_apis/PyQGIS.api"_s ) )
+      {
+        apis->prepare();
+      }
     }
     else if ( settings.value( u"pythonConsole/usePreparedAPIFile"_s, false ).toBool() )
     {
