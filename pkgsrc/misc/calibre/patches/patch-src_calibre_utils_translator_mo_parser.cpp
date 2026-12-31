$NetBSD$

Include the standard C++ declaration of std::free.

--- src/calibre/utils/translator/mo_parser.cpp.orig
+++ src/calibre/utils/translator/mo_parser.cpp
@@ -1,3 +1,4 @@
+#include <cstdlib>
 #include <cstring>
 #include <algorithm>
 #include <optional>
