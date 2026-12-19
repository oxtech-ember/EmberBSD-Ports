$NetBSD: patch-build_gn__processor.py,v 1.2 2026/09/23 08:39:50 ryoon Exp $

Origin: NetBSD pkgsrc. EmberBSD adapted the patch to Firefox 162 (AI-assisted).

--- build/gn_processor.py.orig
+++ build/gn_processor.py
@@ -244,6 +244,8 @@
         "ios": "iOS",
         "openbsd": "OpenBSD",
         "win": "WINNT",
+        "freebsd": "FreeBSD",
+        "netbsd": "NetBSD",
     }
 
     mozbuild_args = {
@@ -1166,17 +1168,17 @@
 
     vars_set = []
     for is_debug in (True, False):
-        for target_os in ("android", "ios", "linux", "mac", "openbsd", "win"):
+        for target_os in ("android", "ios", "linux", "mac", "openbsd", "win", "freebsd", "netbsd"):
             target_cpus = ["x64"]
-            if target_os in ("android", "ios", "linux", "mac", "win", "openbsd"):
+            if target_os in ("android", "ios", "linux", "mac", "win", "openbsd", "freebsd", "netbsd"):
                 target_cpus.append("arm64")
-            if target_os in ("android", "linux"):
+            if target_os in ("android", "linux", "freebsd", "netbsd"):
                 target_cpus.append("arm")
-            if target_os in ("android", "linux", "win"):
+            if target_os in ("android", "linux", "win", "freebsd", "netbsd"):
                 target_cpus.append("x86")
-            if target_os in ("linux", "openbsd"):
+            if target_os in ("linux", "openbsd", "freebsd", "netbsd"):
                 target_cpus.append("riscv64")
-            if target_os == "linux":
+            if target_os in ("linux", "openbsd", "freebsd", "netbsd"):
                 target_cpus.extend(["loong64", "ppc64", "mipsel", "mips64el"])
             for target_cpu in target_cpus:
                 vars = {
@@ -1195,7 +1197,7 @@
                         vars["ozone_platform_x11"] = enable_x11
                         vars_set.append(vars.copy())
                 else:
-                    if target_os == "openbsd":
+                    if target_os in ("openbsd", "freebsd", "netbsd"):
                         vars["ozone_platform_x11"] = True
                     vars_set.append(vars)
 
