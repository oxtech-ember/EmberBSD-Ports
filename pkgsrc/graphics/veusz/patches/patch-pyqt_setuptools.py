Use target PyQt bindings and regenerate incomplete or stale SIP output.

--- pyqt_setuptools.py.orig
+++ pyqt_setuptools.py
@@ -214,13 +214,13 @@
         for sip in sip_sources:
             sip_basename = os.path.basename(sip)[:-4]
             sip_builddir = os.path.join(self.build_temp, 'sip-' + sip_basename)
-            if not os.path.exists(sip_builddir) or self.force:
+            dirname = os.path.join(sip_builddir, 'output', sip_basename)
+            # _sip_compile copies sip.h last. A directory alone can survive interruption.
+            header = os.path.join(dirname, 'sip.h')
+            if (self.force or not os.path.isfile(header) or
+                    os.path.getmtime(header) < max(map(os.path.getmtime, [sip, *depends]))):
                 os.makedirs(sip_builddir, exist_ok=True)
                 self._sip_compile(sip, sip_builddir)
-
-            # files get put in sip_builddir + modulename
-            modulename = os.path.splitext(os.path.basename(sip))[0]
-            dirname = os.path.join(sip_builddir, 'output', modulename)
 
             source_files = [
                 os.path.join(dirname, fn)
