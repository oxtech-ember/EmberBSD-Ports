$NetBSD$

Use target PyQt bindings and libraries for cross builds.

--- setup/build_environment.py.orig
+++ setup/build_environment.py
@@ -18,6 +18,9 @@
 
 @lru_cache(maxsize=2)
 def pyqt_bindings_dir() -> str | None:
+    target = os.environ.get('CALIBRE_PYQT6_BINDINGS_DIR')
+    if target and os.path.isdir(target):
+        return target
     import PyQt6
 
     if getattr(PyQt6, '__file__', None):
@@ -80,7 +83,7 @@
 
 PKGCONFIG = shutil.which('pkg-config')
 PKGCONFIG = os.environ.get('PKG_CONFIG', PKGCONFIG)
-if (islinux or ishaiku) and not PKGCONFIG:
+if (islinux or ishaiku or os.environ.get('CALIBRE_TARGET_PLATFORM') == 'netbsd') and not PKGCONFIG:
     raise SystemExit('Failed to find pkg-config on your system. You can use the environment variable PKG_CONFIG to point to the pkg-config executable')
 
 
@@ -202,7 +205,7 @@
     libjxl_inc_dirs = [sw_inc_dir]
     libjxl_lib_dirs = [sw_lib_dir]
     libjxl_libs = ['jxl', 'jxl_threads', 'jxl_cms']
-elif ismacos:
+elif ismacos and os.environ.get('CALIBRE_TARGET_PLATFORM') != 'netbsd':
     sw = os.environ.get('SW', os.path.expanduser('~/sw'))
     sw_inc_dir = os.path.join(sw, 'include')
     sw_lib_dir = os.path.join(sw, 'lib')
@@ -257,7 +260,7 @@
     libjxl_inc_dirs = pkgconfig_include_dirs('libjxl', 'LIBJXL_INC_DIR', '/usr/include')
     libjxl_lib_dirs = pkgconfig_lib_dirs('libjxl', 'LIBJXL_LIB_DIR', '/usr/lib')
     libjxl_libs = pkgconfig_libs('libjxl', '', 'jxl') + pkgconfig_libs('libjxl_threads', '', 'jxl_threads') + pkgconfig_libs('libjxl_cms', '', 'jxl_cms')
-    for x in ('libavcodec', 'libavformat', 'libavdevice', 'libavfilter', 'libavutil', 'libpostproc', 'libswresample', 'libswscale'):
+    for x in ('libavcodec', 'libavformat', 'libavdevice', 'libavfilter', 'libavutil', 'libswresample', 'libswscale'):
         for inc in pkgconfig_include_dirs(x, '', '/usr/include'):
             if inc and inc not in ffmpeg_inc_dirs:
                 ffmpeg_inc_dirs.append(inc)
