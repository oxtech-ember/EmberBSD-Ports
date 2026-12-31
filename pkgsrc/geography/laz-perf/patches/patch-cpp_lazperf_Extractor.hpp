$NetBSD$

Declare std::string in the header that uses it, including with libc++.

--- cpp/lazperf/Extractor.hpp.orig
+++ cpp/lazperf/Extractor.hpp
@@ -37,4 +37,5 @@
 #include <cstdint>
 #include <cstring>
+#include <string>
 #include <vector>
 
