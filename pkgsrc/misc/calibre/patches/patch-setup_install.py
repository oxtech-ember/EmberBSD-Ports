$NetBSD$

Install scripts and resources for EmberBSD without executing target code on the host.

--- setup/install.py.orig
+++ setup/install.py
@@ -14,7 +14,7 @@
 from setup import Command, __appname__, __version__, basenames, functions, isbsd, ishaiku, islinux, modules
 
 HEADER = '''\
-#!/usr/bin/env python{py_major_version}
+#!@PYTHONBIN@
 
 """
 This is the standard runscript for all of calibre's tools.
@@ -133,7 +133,7 @@
             self.info('\tSHARE:', self.staging_sharedir)
 
     def pre_sub_commands(self, opts):
-        if not (islinux or isbsd or ishaiku):
+        if not (islinux or isbsd or ishaiku or os.environ.get('CALIBRE_TARGET_PLATFORM') == 'netbsd'):
             self.info(
                 '\nSetting up a source based development environment is only '
                 'supported on linux. On other platforms, see the User Manual'
@@ -238,7 +238,9 @@
     ''')
     short_description = 'Install calibre from source'
 
-    sub_commands = ['build', 'gui']
+    # The source release includes Qt forms and resources. Ports builds
+    # extensions before installing and cannot import target PyQt on the host.
+    sub_commands = [] if os.environ.get('CALIBRE_TARGET_PLATFORM') == 'netbsd' else ['build', 'gui']
 
     def add_options(self, parser):
         parser.add_option('--prefix', help='Installation prefix.')
