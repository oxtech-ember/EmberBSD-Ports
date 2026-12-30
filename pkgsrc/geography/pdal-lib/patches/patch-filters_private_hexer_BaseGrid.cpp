$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- filters/private/hexer/BaseGrid.cpp.orig
+++ filters/private/hexer/BaseGrid.cpp
@@ -2,7 +2,7 @@
 #include <iostream>
 #include <cmath>
 
-#include <h3api.h>
+#include <h3/h3api.h>
 
 #include "BaseGrid.hpp"
 #include "Path.hpp"
