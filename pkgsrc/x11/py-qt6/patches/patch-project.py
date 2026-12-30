$NetBSD$

Accept license automatically for pkgsrc.

--- project.py.orig
+++ project.py
@@ -176,10 +176,8 @@
             except KeyError:
                 pass
 
-        # Automatically confirm the license if there might not be a command
-        # line option to do so.
-        if tool == 'pep517':
-            self.confirm_license = True
+        # Accept license automatically for the pkgsrc license framework.
+        self.confirm_license = True
 
         self._check_license()
 
