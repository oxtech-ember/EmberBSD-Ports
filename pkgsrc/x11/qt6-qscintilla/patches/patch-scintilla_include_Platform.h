$NetBSD$

Include <vector>. Platform.h uses std::vector, and libc++ does not
include it indirectly here.

--- scintilla/include/Platform.h.orig
+++ scintilla/include/Platform.h
@@ -84,6 +84,8 @@

 #endif

+#include <vector>
+
 namespace Scintilla {

 typedef float XYPOSITION;
