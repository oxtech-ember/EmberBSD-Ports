$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- filters/private/hexer/HexId.hpp.orig
+++ filters/private/hexer/HexId.hpp
@@ -1,7 +1,7 @@
 #pragma once
 
 #include <cmath>
-#include <h3api.h>
+#include <h3/h3api.h>
 
 namespace hexer
 {
