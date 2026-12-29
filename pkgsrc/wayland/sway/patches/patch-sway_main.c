$NetBSD$

Remove the write-only shutdown flag. wl_display_terminate stops the event loop.

--- sway/main.c.orig
+++ sway/main.c
@@ -26,7 +26,6 @@
 #include "stringop.h"
 #include "util.h"
 
-static bool terminate_request = false;
 static int exit_value = 0;
 static struct rlimit original_nofile_rlimit = {0};
 struct sway_server server = {0};
@@ -38,7 +37,6 @@
 		exit(exit_code);
 	} else {
 		// Running as server
-		terminate_request = true;
 		exit_value = exit_code;
 		ipc_event_shutdown("exit");
 		wl_display_terminate(server.wl_display);
