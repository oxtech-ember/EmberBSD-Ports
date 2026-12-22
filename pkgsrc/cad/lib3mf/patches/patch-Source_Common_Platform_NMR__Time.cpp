$NetBSD$

Declare time() on all supported systems.
Origin: EmberBSD (AI-assisted).

--- Source/Common/Platform/NMR_Time.cpp.orig
+++ Source/Common/Platform/NMR_Time.cpp
@@ -34,7 +34,5 @@
 #include "Common/NMR_Exception.h"

-#ifdef _WIN32
 #include <time.h>
-#endif // _WIN32

 namespace NMR {
