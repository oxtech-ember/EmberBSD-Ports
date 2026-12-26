$NetBSD$

Include the NetBSD link map declarations for shared-library diagnostics.

--- litert/cc/internal/litert_shared_library.h.orig
+++ litert/cc/internal/litert_shared_library.h
@@ -31,7 +31,7 @@
 #if !LITERT_WINDOWS_OS
 #include <dlfcn.h>
 
-#if defined(_GNU_SOURCE) && !defined(__ANDROID__) && !defined(__APPLE__)
+#if (defined(_GNU_SOURCE) || defined(__NetBSD__)) && !defined(__ANDROID__) && !defined(__APPLE__)
 #define LITERT_IMPLEMENT_SHARED_LIBRARY_INFO 1
 #include <link.h>
 #endif
