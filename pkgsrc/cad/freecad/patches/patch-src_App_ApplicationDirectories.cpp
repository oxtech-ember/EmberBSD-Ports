$NetBSD$

Use the NetBSD process pathname query for the GUI and FreeCADCmd.
Check the returned pathname before deriving the module search path.

--- src/App/ApplicationDirectories.cpp.orig
+++ src/App/ApplicationDirectories.cpp
@@ -699,8 +699,9 @@
 #include <cstdio>
 #include <cstdlib>
 #include <sys/param.h>
-#if defined(__FreeBSD__)
+#if defined(FC_OS_BSD)
 #include <sys/sysctl.h>
+#include <unistd.h>
 #endif

 fs::path ApplicationDirectories::findHomePath(const char* sCall)
@@ -728,14 +729,17 @@
         // able to load its modules.
         char resolved[PATH_MAX];
 #if defined(FC_OS_BSD)
-        int mib[4];
-        mib[0] = CTL_KERN;
-        mib[1] = KERN_PROC;
-        mib[2] = KERN_PROC_PATHNAME;
-        mib[3] = -1;
+#if defined(__NetBSD__)
+        int mib[4] = {CTL_KERN, KERN_PROC_ARGS, getpid(), KERN_PROC_PATHNAME};
+#else
+        int mib[4] = {CTL_KERN, KERN_PROC, KERN_PROC_PATHNAME, -1};
+#endif
         size_t cb = sizeof(resolved);
-        sysctl(mib, 4, resolved, &cb, NULL, 0);
-        int nchars = strlen(resolved);
+        if (sysctl(mib, 4, resolved, &cb, nullptr, 0) != 0 || cb <= 1
+            || cb > sizeof(resolved) || resolved[0] != '/' || resolved[cb - 1] != '\0') {
+            throw Base::FileSystemError("Cannot determine the absolute path of the executable");
+        }
+        int nchars = static_cast<int>(cb - 1);
 #else
         int nchars = readlink("/proc/self/exe", resolved, PATH_MAX);
 #endif
