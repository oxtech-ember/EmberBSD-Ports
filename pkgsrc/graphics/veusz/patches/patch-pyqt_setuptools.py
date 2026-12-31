Use the target PyQt bindings and resume SIP generation in an existing build directory.

--- pyqt_setuptools.py.orig
+++ pyqt_setuptools.py
@@ -14,7 +14,6 @@
 except ImportError:
     import tomli as tomllib
 
-from sysconfig import get_path
 from setuptools.command.build_ext import build_ext
 
 ##################################################################
@@ -202,7 +201,7 @@
 
         # Create the temporary directory if it does not exist already
         if not os.path.isdir(self.build_temp):
-            os.makedirs(self.build_temp)
+            os.makedirs(self.build_temp, exist_ok=True)
 
         # Collect the names of the source (.sip) files
         sip_sources = []
@@ -214,13 +213,13 @@
         for sip in sip_sources:
             sip_basename = os.path.basename(sip)[:-4]
             sip_builddir = os.path.join(self.build_temp, 'sip-' + sip_basename)
-            if not os.path.exists(sip_builddir) or self.force:
+            dirname = os.path.join(sip_builddir, 'output', sip_basename)
+            # _sip_compile copies sip.h last. A directory alone can survive interruption.
+            header = os.path.join(dirname, 'sip.h')
+            if (self.force or not os.path.isfile(header) or
+                    os.path.getmtime(header) < max(map(os.path.getmtime, [sip, *depends]))):
                 os.makedirs(sip_builddir, exist_ok=True)
                 self._sip_compile(sip, sip_builddir)
-
-            # files get put in sip_builddir + modulename
-            modulename = os.path.splitext(os.path.basename(sip))[0]
-            dirname = os.path.join(sip_builddir, 'output', modulename)
 
             source_files = [
                 os.path.join(dirname, fn)
@@ -235,16 +234,8 @@
     def _sip_compile(self, source, sip_builddir):
         """Compile sip file to sources."""
 
-        pyqt6_include_dir = os.path.join(
-            get_path('platlib'), 'PyQt6', 'bindings')
-        if not os.path.isdir(pyqt6_include_dir):
-            # debian doesn't put the files in platlib
-            import PyQt6
-            pyqt6_include_dir = os.path.join(
-                os.path.dirname(PyQt6.__file__), 'bindings')
-            if not os.path.isdir(pyqt6_include_dir):
-                raise RuntimeError('Could not find PyQt6 bindings directory')
-
+        # The package supplies bindings for the target Python and Qt.
+        pyqt6_include_dir = os.environ['EMBER_QT_PY_SIPDIR']
         pyqt6_toml = os.path.join(pyqt6_include_dir, 'QtCore', 'QtCore.toml')
 
         with open(pyqt6_toml, 'rb') as fin:
@@ -256,7 +247,7 @@
 
         # location of sip output files
         output_dir = os.path.abspath(os.path.join(sip_builddir, 'output'))
-        os.makedirs(output_dir)
+        os.makedirs(output_dir, exist_ok=True)
 
         def toml_esc(s):
             s = s.replace("\\", "\\\\").replace('"', r'\"')
