$NetBSD$

Include the POSIX declarations on NetBSD.

--- src/ptex/PtexWriter.cpp.orig
+++ src/ptex/PtexWriter.cpp
@@ -42,7 +42,7 @@
 #include <algorithm>
 #include <iostream>
 #include <sstream>
-#if defined(__FreeBSD__)
+#if defined(__FreeBSD__) || defined(__NetBSD__)
     #include <unistd.h>
     #include <stddef.h>
 #endif
