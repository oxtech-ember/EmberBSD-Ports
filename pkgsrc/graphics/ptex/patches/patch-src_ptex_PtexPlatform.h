$NetBSD$

Use the alloca declaration from stdlib.h on NetBSD.

--- src/ptex/PtexPlatform.h.orig
+++ src/ptex/PtexPlatform.h
@@ -70,7 +70,7 @@
 
 // linux/unix/posix
 #include <stdlib.h>
-#if !defined(__FreeBSD__)
+#if !defined(__FreeBSD__) && !defined(__NetBSD__)
     #include <alloca.h>
 #endif
 #include <string.h>
