$NetBSD$

The header uses std::vector directly. Include its defining header instead
of relying on incidental declarations from another standard header.

Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- include/GeographicLib/Trigfun.hpp.orig
+++ include/GeographicLib/Trigfun.hpp
@@ -14,6 +14,7 @@
 
 #include <functional>
 #include <utility>
+#include <vector>
 
 #if defined(_MSC_VER)
 // Squelch warnings about dll vs vector
