Use the buildlinked target headers without importing host NumPy.

--- setup.py.orig
+++ setup.py
@@ -28,5 +28,4 @@
 import glob
 import os
-import numpy
 
 from setuptools import setup, Extension
@@ -117,5 +116,5 @@
             language="c++",
             include_dirs=[
-                'src/threed', numpy.get_include()
+                'src/threed', os.environ['NUMPY_INCLUDE_DIR']
             ],
         ),
@@ -150,5 +149,5 @@
                 'src/nc_cntr/_nc_cntr.c'
             ],
-            include_dirs=[numpy.get_include()]
+            include_dirs=[os.environ['NUMPY_INCLUDE_DIR']]
         ),
 
@@ -169,5 +168,5 @@
             include_dirs=[
                 'src/qtloops',
-                numpy.get_include()
+                os.environ['NUMPY_INCLUDE_DIR']
             ],
         ),
