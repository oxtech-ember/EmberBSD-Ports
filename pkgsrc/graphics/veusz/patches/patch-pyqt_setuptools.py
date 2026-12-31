--- pyqt_setuptools.py.orig
+++ pyqt_setuptools.py
@@ -235,7 +235,7 @@
     def _sip_compile(self, source, sip_builddir):
         """Compile sip file to sources."""
 
-        pyqt6_include_dir = os.path.join(
+        pyqt6_include_dir = os.environ.get('EMBER_QT_PY_SIPDIR') or os.path.join(
             get_path('platlib'), 'PyQt6', 'bindings')
         if not os.path.isdir(pyqt6_include_dir):
             # debian doesn't put the files in platlib
