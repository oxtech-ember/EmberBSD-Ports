$NetBSD: patch-librecad_src_main_qc__applicationwindow.cpp,v 1.2 2019/10/26 12:23:01 kamil Exp $

ignore files in the plugins directory that do not contain a platform plugin suffix

--- librecad/src/main/qc_applicationwindow.cpp.orig
+++ librecad/src/main/qc_applicationwindow.cpp
@@ -1388,7 +1388,11 @@
             if (!fileName.contains(".dylib"))
                 continue;
             #endif
-#if (defined (_WIN32) || defined (_WIN32) || defined (_WIN64))
+#if defined(Q_OS_UNIX) && !defined(Q_OS_MAC)
+            if (!fileName.contains(".so"))
+                continue;
+#endif
+#if (defined (_WIN32) || defined (_WIN64))
             if (!fileName.contains(".dll"))
                 continue;
 #endif
