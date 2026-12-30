$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/libbase/cmsg.cpp.orig
+++ vendor/libbase/cmsg.cpp
@@ -20,7 +20,7 @@
 #include <fcntl.h>
 #include <stdlib.h>
 #include <sys/socket.h>
-#include <sys/user.h>
+#include <unistd.h>
 
 #include <memory>
 
