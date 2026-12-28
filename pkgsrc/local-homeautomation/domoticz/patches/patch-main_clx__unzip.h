$NetBSD$

Use the public include path from minizip-ng.
Origin: EmberBSD contributors (AI-assisted).

--- main/clx_unzip.h.orig
+++ main/clx_unzip.h
@@ -40,7 +40,7 @@
 #include <ios>
 //#include "config.h"
 //#include "shared_ptr.h"
-#include <minizip/unzip.h>
+#include <minizip-ng/unzip.h>
 #include <boost/shared_ptr.hpp>
 
 #ifdef CLX_ENABLE_AUTOLINK
