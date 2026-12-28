$NetBSD$

Use the installed libwebem API instead of vendored headers.
Origin: EmberBSD contributors (AI-assisted).

--- mcpserver/McpSseSession.h.orig
+++ mcpserver/McpSseSession.h
@@ -8,8 +8,8 @@
 #include <atomic>
 #include <ctime>
 #include "../main/Logger.h"
-#include "../extern/libwebem/include/libwebem/session.h"
-#include "../extern/libwebem/include/libwebem/ISseHandler.h"
+#include <libwebem/session.h>
+#include <libwebem/ISseHandler.h>
 
 struct CMcpSession
 {
