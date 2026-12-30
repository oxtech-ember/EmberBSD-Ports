$NetBSD$

Include the declaration of std::terminate directly.

--- plugins/link/link.cpp.orig
+++ plugins/link/link.cpp
@@ -4,6 +4,7 @@
 // Mumble source tree or at <https://www.mumble.info/LICENSE>.
 
 #include <chrono>
+#include <exception>
 #include <codecvt>
 #include <cstdint>
 #include <cstring>
