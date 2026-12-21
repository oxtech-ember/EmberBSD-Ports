$NetBSD$

Use the same zstd headers and library for both Python backends.
Origin: EmberBSD contributors (AI-assisted).

--- make_cffi.py.orig
+++ make_cffi.py
@@ -18,18 +18,11 @@
 
 HERE = os.path.abspath(os.path.dirname(__file__))
 
-SOURCES = [
-    "zstd/zstd.c",
-]
-
-# Headers whose preprocessed output will be fed into cdef().
+# Parse the target headers that match the linked library.
+INCLUDE_DIRS = [os.environ["ZSTD_INCLUDE_DIR"]]
 HEADERS = [
-    os.path.join(HERE, "zstd", p)
+    os.path.join(INCLUDE_DIRS[0], p)
     for p in ("zstd_errors.h", "zstd.h", "zdict.h")
-]
-
-INCLUDE_DIRS = [
-    os.path.join(HERE, "zstd"),
 ]
 
 # cffi can't parse some of the primitives in zstd.h. So we invoke the
@@ -191,7 +184,7 @@
 #define ZDICT_DISABLE_DEPRECATE_WARNINGS
 #include <zdict.h>
 """,
-    sources=SOURCES,
+    libraries=["zstd"],
     include_dirs=INCLUDE_DIRS,
     define_macros=define_macros,
 )
