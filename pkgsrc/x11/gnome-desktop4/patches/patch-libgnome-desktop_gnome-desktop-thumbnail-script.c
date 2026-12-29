$NetBSD$

--- libgnome-desktop/gnome-desktop-thumbnail-script.c.orig
+++ libgnome-desktop/gnome-desktop-thumbnail-script.c
@@ -31,11 +31,11 @@
 #include <glib/gstdio.h>
 #include <string.h>
 #include <stdlib.h>
-#include <sys/personality.h>
 #include <sys/stat.h>
 #include <fcntl.h>
 
 #ifdef ENABLE_SECCOMP
+#include <sys/personality.h>
 #include <errno.h>
 #include <sys/socket.h>
 #include <sys/ioctl.h>
