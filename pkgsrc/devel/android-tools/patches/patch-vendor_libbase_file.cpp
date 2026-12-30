$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/libbase/file.cpp.orig
+++ vendor/libbase/file.cpp
@@ -24,6 +24,9 @@
 #include <stdlib.h>
 #include <string.h>
 #include <sys/param.h>
+#if defined(__NetBSD__)
+#include <sys/sysctl.h>
+#endif
 #include <sys/stat.h>
 #include <sys/types.h>
 #include <unistd.h>
@@ -495,7 +498,13 @@
 #endif
 
 std::string GetExecutablePath() {
-#if defined(__linux__)
+#if defined(__NetBSD__)
+  int mib[] = {CTL_KERN, KERN_PROC_ARGS, -1, KERN_PROC_PATHNAME};
+  char path[PATH_MAX];
+  size_t len = sizeof(path);
+  if (sysctl(mib, 4, path, &len, nullptr, 0) == -1 || len == 0) return "";
+  return std::string(path, strnlen(path, len));
+#elif defined(__linux__)
   std::string path;
   android::base::Readlink("/proc/self/exe", &path);
   return path;
