$NetBSD$

Include the NetBSD UUID header for the native UUID API.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- bondcpp/src/bond.cpp.orig
+++ bondcpp/src/bond.cpp
@@ -34,7 +34,11 @@
 #ifdef _WIN32
 #include <Rpc.h>
 #else
+#if defined(__NetBSD__)
+#include <uuid.h>
+#else
 #include <uuid/uuid.h>
+#endif
 #endif
 
 #include <algorithm>
