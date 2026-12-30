$NetBSD$

--- src/tl/tl/tlFileUtils.cc.orig
+++ src/tl/tl/tlFileUtils.cc
@@ -67,7 +67,7 @@
 
 #endif
 
-#if defined(__FreeBSD__)
+#if defined(__FreeBSD__) || defined(__NetBSD__)
 
 #include <sys/types.h>
 #include <sys/sysctl.h>
@@ -1025,6 +1025,26 @@
   }
   return "";
 
+#elif defined (__NetBSD__)
+
+  char path[PATH_MAX] = { 0 };
+  size_t len = sizeof (path);
+  const int mib[4] = {CTL_KERN, KERN_PROC_ARGS, -1, KERN_PROC_PATHNAME};
+  if (sysctl(&mib[0], 4, &path, &len, NULL, 0) == 0 && len > 0 && len <= sizeof (path)) {
+    path[sizeof (path) - 1] = '\0';
+    if (path[0] != '\0') {
+      return path;
+    }
+  }
+
+  //  procfs is optional on NetBSD; use it if the sysctl query failed.
+  ssize_t n = readlink ("/proc/curproc/exe", path, sizeof (path) - 1);
+  if (n > 0) {
+    path[n] = '\0';
+    return path;
+  }
+  return "";
+
 #else
 
   std::string pf = tl::sprintf ("/proc/%d/exe", getpid ());
