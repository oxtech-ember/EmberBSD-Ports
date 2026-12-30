$NetBSD$

--- port/cpl_vsil_cache.cpp.orig
+++ port/cpl_vsil_cache.cpp
@@ -15,6 +15,7 @@
 #include "cpl_vsi_virtual.h"
 
 #include <cstddef>
+#include <cstdlib>
 #include <cstring>
 
 #include <algorithm>
