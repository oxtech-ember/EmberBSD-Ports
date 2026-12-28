$NetBSD$

Use the public include path from minizip-ng.
Origin: EmberBSD contributors (AI-assisted).

--- include/libwebem/request_handler.h.orig
+++ include/libwebem/request_handler.h
@@ -14,7 +14,7 @@
 #include <string>
 #include "IWebServerLogger.h"
 #ifndef WEBSERVER_DONT_USE_ZIP
-	#include <minizip/unzip.h>
+	#include <minizip-ng/unzip.h>
 #endif
 
 namespace http {
