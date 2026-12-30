$NetBSD$

Use target QScintilla and Python ABI information for cross builds.

--- Python/project.py.orig
+++ Python/project.py
@@ -19,6 +19,7 @@
 
 
 import os
+import re
 
 from pyqtbuild import PyQtBindings, PyQtProject
 from sipbuild import Option
@@ -46,6 +47,15 @@
 
         super().apply_user_defaults(tool)
 
+        # Use target Python ABI values while cross-building the wheel.
+        if 'QSCI_TARGET_HEADER' in os.environ:
+            self.py_platform = 'netbsd'
+            self.py_include_dir = os.environ['EMBER_QT_PYINC']
+            self.py_pylib_dir = os.environ['EMBER_QT_PYLIB']
+            self.py_pylib_lib = f'python{self.py_major_version}.{self.py_minor_version}'
+            self.py_pylib_shlib = 'lib' + self.py_pylib_lib + '.so'
+            self.sip_include_dirs.append(os.environ['EMBER_QT_PY_SIPDIR'])
+
         if not self.qsci_external_lib:
             # If a directory to install the .api files was given then add the
             # bundled .api files as well.
@@ -175,8 +185,25 @@
     def is_buildable(self):
         """ Return True if the bindings are buildable. """
 
-        # We need to check the compatibility of an external QScintilla library.
+        # Check external QScintilla compatibility against the target header.
         if self.project.qsci_external_lib:
+            target_header = os.environ.get('QSCI_TARGET_HEADER')
+            if target_header:
+                version = version_str = None
+                with open(target_header, encoding='ascii') as f:
+                    for line in f:
+                        match = re.match(r'^\s*#\s*define\s+QSCINTILLA_VERSION\s+(\S+)', line)
+                        if match:
+                            version = str(int(match.group(1), 0))
+                        match = re.match(r'^\s*#\s*define\s+QSCINTILLA_VERSION_STR\s+"([^"]+)"', line)
+                        if match:
+                            version_str = match.group(1)
+                        if version is not None and version_str is not None:
+                            break
+                if version is None or version_str is None:
+                    raise ValueError('target qsciglobal.h is missing QScintilla version defines')
+                return self.handle_test_output([version, version_str])
+
             return super().is_buildable()
 
         return True
