$NetBSD$

Use the installed shared libraries and matching generated headers.
The binding also includes private headers from the same source release.

--- python/setup.py.orig
+++ python/setup.py
@@ -100,54 +100,12 @@
 
   def build_extension(self, ext):
-    cflags, libs = get_cflags_and_libs('../build')
-    abseil_libs = find_abseil_lib('../build')
-
-    if len(libs) == 0:
-      cflags, libs = get_cflags_and_libs('./build')
-      abseil_libs = find_abseil_lib('./build')
-
-    if len(libs) == 0:
-      subprocess.check_call(['./build_bundled.sh'])
-      cflags, libs = get_cflags_and_libs('./build')
-      abseil_libs = find_abseil_lib('./build')
-
-    # Fix compile on some versions of Mac OSX
-    # See: https://github.com/neulab/xnmt/issues/199
-    if sys.platform == 'darwin':
-      #  non GNU linker
-      cflags.append('-mmacosx-version-min=10.9')
-      # get correct SDK path by xcrun
-      sdk_path = (
-          subprocess.check_output(['xcrun', '--show-sdk-path']).decode().strip()
-      )
-      libs.extend(['-stdlib=libc++', f'-isysroot{sdk_path}'])
-      libs.extend(abseil_libs)
-      libs.append('-Wl,-dead_strip')
-      libs.append('-Wl,-exported_symbols_list,exports_mac.txt')
-    elif sys.platform == 'aix':
-      #  non GNU linker
-      libs.extend(abseil_libs)
-      libs.append('-Wl,-bE:exports_aix.txt')
-      cflags.append('-Wl,-s')
-      libs.append('-Wl,-s')
-      libs.append('-fopenmp')
-      cflags.append('-fopenmp')
-    else:
-      # GNU linker
-      libs = (
-          ['-Wl,--start-group']
-          + libs
-          + abseil_libs
-          + ['-lgomp', '-Wl,--end-group']
-      )
-      libs.append('-Wl,--gc-sections')
-      libs.append('-Wl,--version-script=exports.txt')
-      cflags.append('-Wl,-strip-all')
-      libs.append('-Wl,-strip-all')
-
-    if sys.platform == 'linux':
-      libs.append('-Wl,-Bsymbolic')
-      libs.append('-fopenmp')
-      cflags.append('-fopenmp')
+    # Use target headers and libraries from pkgsrc, including in a cross build.
+    deps = ['pybind11', 'protobuf-lite', 'absl_status', 'absl_synchronization']
+    cflags = ['-std=c++20', '-I../src', '-I../lite']
+    cflags += subprocess.check_output(['pkg-config', '--cflags'] + deps,
+                                      text=True).split()
+    libs = ['-lsentencepiece_train', '-lsentencepiece']
+    libs += subprocess.check_output(['pkg-config', '--libs'] + deps,
+                                    text=True).split()
 
     if is_gil_disabled():
