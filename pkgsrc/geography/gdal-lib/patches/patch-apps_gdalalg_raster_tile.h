$NetBSD$

--- apps/gdalalg_raster_tile.h.orig
+++ apps/gdalalg_raster_tile.h
@@ -17,6 +17,7 @@
 
 #include "cpl_string.h"
 
+#include <atomic>
 #include <limits>
 
 //! @cond Doxygen_Suppress
