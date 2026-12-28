$NetBSD$

Use the public include path from minizip-ng.
Origin: EmberBSD contributors (AI-assisted).

--- src/request_handler.cpp.orig
+++ src/request_handler.cpp
@@ -27,7 +27,7 @@
 #include "GZipHelper.h"
 #endif
 #ifndef WEBSERVER_DONT_USE_ZIP
-	#include <minizip/unzip.h>
+	#include <minizip-ng/unzip.h>
 	#ifdef WIN32
 		#include <minizip/iowin32.h>
 	#endif
