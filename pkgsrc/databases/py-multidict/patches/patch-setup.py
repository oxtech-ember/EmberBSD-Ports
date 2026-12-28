$NetBSD: patch-setup.py,v 1.1 2026/09/10 11:32:24 adam Exp $
# Origin: pkgsrc and EmberBSD contributors (AI-assisted).

Use the package optimization flags. Build the public extension only.
The test modules must not depend on the presence of Cython on the host.

--- setup.py.orig
+++ setup.py
@@ -16,7 +16,7 @@
 if sys.implementation.name != "cpython":
     NO_EXTENSIONS = True
 
-CFLAGS = ["-O0", "-g3", "-UNDEBUG"] if DEBUG_BUILD else ["-O3", "-DNDEBUG"]
+CFLAGS = ["-O0", "-g3", "-UNDEBUG"] if DEBUG_BUILD else ["-DNDEBUG"]
 LDFLAGS = []
 
 if NO_FREELIST:
@@ -60,13 +60,6 @@
         extra_compile_args=CFLAGS,
         extra_link_args=LDFLAGS,
     ),
-    # Exercises the public C API capsule from tests; not for normal use.
-    Extension(
-        "multidict._testcapi",
-        ["multidict/_testcapi.c"],
-        extra_compile_args=CFLAGS,
-        extra_link_args=LDFLAGS,
-    ),
 ]
 
 
@@ -104,31 +97,6 @@
 
 
 if not NO_EXTENSIONS:
-    try:
-        from Cython.Build import cythonize
-    except ImportError:
-        cythonize = None
-
-    if cythonize is not None:
-        # Only built when Cython happens to be available at build time
-        # (deliberately, via `pip install Cython` + `--no-build-isolation`
-        # -- see AGENTS.md). Never a real dependency: absent from ordinary
-        # installs and from every release wheel, which build in isolation
-        # without it.
-        extensions += cythonize(
-            [
-                Extension(
-                    "multidict._testcyapi",
-                    ["multidict/_testcyapi.pyx"],
-                    # Cython's generated code includes CPython's internal
-                    # headers, which are not -Wconversion clean.
-                    extra_compile_args=[f for f in CFLAGS if f != "-Wconversion"],
-                    extra_link_args=LDFLAGS,
-                ),
-            ],
-            language_level=3,
-        )
-
     print("*********************")
     print("* Accelerated build *")
     print("*********************")
