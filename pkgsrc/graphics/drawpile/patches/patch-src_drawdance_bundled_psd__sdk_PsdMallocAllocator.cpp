$NetBSD$

--- src/drawdance/bundled/psd_sdk/PsdMallocAllocator.cpp.orig
+++ src/drawdance/bundled/psd_sdk/PsdMallocAllocator.cpp
@@ -4,7 +4,7 @@
 #include "PsdPch.h"
 #include "PsdMallocAllocator.h"
 
-#if defined(__APPLE__)
+#if defined(__APPLE__) || defined(__NetBSD__)
 #include <stdlib.h>
 #include <errno.h>
 #else
@@ -18,7 +18,7 @@
 // ---------------------------------------------------------------------------------------------------------------------
 void* MallocAllocator::DoAllocate(size_t size, size_t alignment)
 {
-#if defined(__APPLE__)
+#if defined(__APPLE__) || defined(__NetBSD__)
     void *m = 0;
     size_t minAlignment = sizeof(void *);
     while (alignment > minAlignment) {

