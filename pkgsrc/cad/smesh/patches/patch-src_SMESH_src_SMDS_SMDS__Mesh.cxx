$NetBSD$

sysinfo is a Linux-only interface; retain the existing fallback elsewhere.

--- src/SMESH/src/SMDS/SMDS_Mesh.cxx.orig
+++ src/SMESH/src/SMDS/SMDS_Mesh.cxx
@@ -51,5 +51,5 @@
 #include <boost/container/flat_set.hpp>

-#if !defined WIN32 && !defined __APPLE__
+#if defined(__linux__)
 #include <sys/sysinfo.h>
 #endif
@@ -73,5 +73,5 @@
 {
   return -1;
-#if !defined WIN32 && !defined __APPLE__
+#if defined(__linux__)
   struct sysinfo si;
   int err = sysinfo( &si );
