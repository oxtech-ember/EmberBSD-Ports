$NetBSD$

Include the header that declares std::back_inserter for the damage
planner and repair code. libc++ does not include it through <algorithm>.

--- src/libpar2internal.h.orig
+++ src/libpar2internal.h
@@ -204,6 +204,7 @@
 #include <string>
 #include <sstream>
 #include <algorithm>
+#include <iterator>
 #include <memory>
 #include <new>
 #include <limits>
