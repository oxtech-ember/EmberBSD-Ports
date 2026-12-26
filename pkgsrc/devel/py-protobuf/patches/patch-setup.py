$NetBSD$

Use the upb library, descriptor mini-tables and UTF-8 checks from Ports.
Keep the Python-specific descriptor definitions from this release.
Origin: EmberBSD (AI-assisted).

--- setup.py.orig
+++ setup.py
@@ -46,10 +46,9 @@
 fasttable_decoder_enabled = False
 
 srcs = (
-    glob.glob('google/protobuf/*.c')
+    glob.glob('google/protobuf/*.upb.c')
+    + glob.glob('google/protobuf/*.upbdefs.c')
     + glob.glob('python/**/*.c', recursive=True)
-    + glob.glob('upb/**/*.c', recursive=True)
-    + glob.glob('utf8_range/*.c')
 )
 
 if not fasttable_decoder_enabled:
@@ -86,7 +85,8 @@
         Extension(
             'google._upb._message',
             srcs,
-            include_dirs=[current_dir, os.path.join(current_dir, 'utf8_range')],
+            include_dirs=[current_dir],
+            libraries=['upb', 'utf8_range'],
             language='c',
             extra_link_args=extra_link_args,
             extra_compile_args=extra_compile_args,
