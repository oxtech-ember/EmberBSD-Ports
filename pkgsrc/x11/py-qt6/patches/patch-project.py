$NetBSD$

Use the pkgsrc license framework, cross Python ABI and measured Qt
cfgtest results. Keep the compile-only probes in PyQt-builder.

--- project.py.orig
+++ project.py
@@ -19,12 +19,26 @@
 
 
 import glob
+import json
 import os
 import sys
 
-from pyqtbuild import PyQtBindings, PyQtProject, QmakeTargetInstallable
+from pyqtbuild import PyQtBindings as BaseBindings, PyQtProject, QmakeTargetInstallable
 from sipbuild import (Buildable, BuildableModule, Installable, Option,
         UserException)
+
+
+class PyQtBindings(BaseBindings):
+    def is_buildable(self):
+        # Only external cfgtest programs require target execution.
+        results = os.environ.get('EMBER_QT_TESTS')
+        probe = os.path.join(self.project.tests_dir, 'cfgtest_' + self.name + '.cpp')
+        if results and os.path.isfile(probe):
+            with open(results, encoding='utf-8') as f:
+                features = json.load(f)
+            return self.handle_test_output(features[self.name])
+
+        return super().is_buildable()
 
 
 class PyQt(PyQtProject):
@@ -54,6 +68,13 @@
     def apply_user_defaults(self, tool):
         """ Set default values where needed. """
 
+        if 'EMBER_QT_TESTS' in os.environ:
+            self.py_platform = 'netbsd'
+            self.py_include_dir = os.environ['EMBER_QT_PYINC']
+            self.py_pylib_dir = os.environ['EMBER_QT_PYLIB']
+            self.py_pylib_lib = f'python{self.py_major_version}.{self.py_minor_version}'
+            self.py_pylib_shlib = 'lib' + self.py_pylib_lib + '.so'
+
         if self.license_dir is None:
             self.license_dir = os.path.join(self.root_dir, 'sip')
         else:
@@ -176,10 +197,8 @@
             except KeyError:
                 pass
 
-        # Automatically confirm the license if there might not be a command
-        # line option to do so.
-        if tool == 'pep517':
-            self.confirm_license = True
+        # Accept license automatically for the pkgsrc license framework.
+        self.confirm_license = True
 
         self._check_license()
 
