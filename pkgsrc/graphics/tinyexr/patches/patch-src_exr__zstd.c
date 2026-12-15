Use the common zstd provider in hosted builds; retain the upstream freestanding path.

--- src/exr_zstd.c.orig
+++ src/exr_zstd.c
@@ -9,5 +9,13 @@
 #include "exr_internal.h"
 #include "exr_safec_helpers.h"
+#ifdef EXR_FREESTANDING
 #include "tinyexr_zstd.h"
+#else
+#include <zstd.h>
+#define tinyexr_zstd_compress ZSTD_compress
+#define tinyexr_zstd_decompress ZSTD_decompress
+#define tinyexr_zstd_compress_bound ZSTD_compressBound
+#define tinyexr_zstd_is_error ZSTD_isError
+#endif
 
 #define EXR_ZSTD_LEVEL 3
