$NetBSD$

Use glibc allocator diagnostics only on Linux.

--- src/SMESH/src/SMESH/memoire.h.orig
+++ src/SMESH/src/SMESH/memoire.h
@@ -21,7 +21,5 @@
 #define _MEMOIRE_H_

-#ifdef __APPLE__
-#include <stdlib.h>
-#else
+#if defined(__linux__)
 #include <malloc.h>
 #endif
@@ -32,5 +30,5 @@
 void memostat(const char* f, int l)
 {
-#if defined WIN32 || defined __APPLE__
+#if !defined(__linux__)
         //rnv: TODO: find alternative of the malloc_stats() on windows platform
 #else
