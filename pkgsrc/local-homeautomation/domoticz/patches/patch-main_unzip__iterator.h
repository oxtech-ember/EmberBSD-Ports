$NetBSD$

Use the public include path from minizip-ng.
Origin: EmberBSD contributors (AI-assisted).

--- main/unzip_iterator.h.orig
+++ main/unzip_iterator.h
@@ -41,7 +41,7 @@
 #include <memory>
 #include <string>
 #include <cstdlib>
-#include <minizip/unzip.h>
+#include <minizip-ng/unzip.h>
 #include <zlib.h>
 #include "unzip_stream.h"
 
