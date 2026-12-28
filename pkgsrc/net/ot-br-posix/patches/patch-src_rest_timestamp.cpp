$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/rest/timestamp.cpp.orig
+++ src/rest/timestamp.cpp
@@ -29,6 +29,7 @@
 #include "timestamp.hpp"
 
 #include <chrono>
+#include <cstdlib>
 #include <ctime>
 // #include <iomanip>
 // #include <sstream>
