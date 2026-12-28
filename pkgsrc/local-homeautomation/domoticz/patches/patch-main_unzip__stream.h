$NetBSD$

Use the public include path from minizip-ng.
Origin: EmberBSD contributors (AI-assisted).

--- main/unzip_stream.h.orig
+++ main/unzip_stream.h
@@ -39,7 +39,7 @@
 #include <cstring>
 #include <string>
 #include <istream>
-#include <minizip/unzip.h>
+#include <minizip-ng/unzip.h>
 
 namespace clx {
 	/* --------------------------------------------------------------------- */
