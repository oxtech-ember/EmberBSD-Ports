$NetBSD$

Use target buildlink paths for a cross-built wheel. The PyPI sdist includes
pre-generated SWIG sources; do not assume the GDAL source-tree runner layout
or import host NumPy to discover target headers.

--- setup.py.orig
+++ setup.py
@@ -46,14 +46,8 @@
 # Switches
 # ---------------------------------------------------------------------------
 
-is_standalone_build = not os.path.exists('/home/runner/work/gdal/gdal/python_pkgs/swig/python')
-
-if is_standalone_build:
-    include_dirs = []
-    library_dirs = []
-else:
-    include_dirs = ['/home/runner/work/gdal/gdal/python_pkgs/port', '/home/runner/work/gdal/gdal/port', '/home/runner/work/gdal/gdal/python_pkgs/gcore', '/home/runner/work/gdal/gdal/gcore',  '/home/runner/work/gdal/gdal/gcore/multidim', '/home/runner/work/gdal/gdal/alg', '/home/runner/work/gdal/gdal/ogr/', '/home/runner/work/gdal/gdal/ogr/ogrsf_frmts', '/home/runner/work/gdal/gdal/gnm', '/home/runner/work/gdal/gdal/apps']
-    library_dirs = ['/home/runner/work/gdal/gdal/python_pkgs']
+include_dirs = [p for p in os.environ.get('GDAL_PYTHON_INCLUDE_DIRS', '').split(os.pathsep) if p]
+library_dirs = [p for p in os.environ.get('GDAL_PYTHON_LIBRARY_DIRS', '').split(os.pathsep) if p]
 libraries = ['gdal']
 
 
@@ -185,7 +179,7 @@
 # Imports
 # ---------------------------------------------------------------------------
 
-numpy_include_dir = '.'
+numpy_include_dir = os.environ.get('GDAL_PYTHON_NUMPY_INCLUDE_DIR', '.')
 numpy_error_msg = ""
 
 do_numpy_detection = True
@@ -196,7 +190,11 @@
     elif v not in ('NO', '0', 'OFF', 'FALSE'):
         raise Exception("Unrecognized value for GDAL_PYTHON_BINDINGS_WITHOUT_NUMPY")
 
-if do_numpy_detection:
+if "GDAL_PYTHON_NUMPY_INCLUDE_DIR" in os.environ:
+    HAVE_NUMPY = bool(numpy_include_dir and numpy_include_dir != '.')
+    if not HAVE_NUMPY:
+        raise Exception("GDAL_PYTHON_NUMPY_INCLUDE_DIR must name the target NumPy headers")
+elif do_numpy_detection:
     try:
         numpy_include_dir = get_numpy_include()
         HAVE_NUMPY = numpy_include_dir != '.'
@@ -231,7 +229,7 @@
         build_ext.initialize_options(self)
 
         self.numpy_include_dir = numpy_include_dir
-        self.gdal_config = self.GDAL_CONFIG
+        self.gdal_config = os.environ.get('GDAL_CONFIG', self.GDAL_CONFIG)
         self.extra_cflags = []
         self.parallel = True
 
