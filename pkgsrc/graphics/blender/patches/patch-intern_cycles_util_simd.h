$NetBSD$

Allow intentional double comparisons in the external SSE2NEON header.
Keep the Cycles diagnostics for all application code.
Origin: EmberBSD (AI-assisted).

--- intern/cycles/util/simd.h.orig
+++ intern/cycles/util/simd.h
@@ -26,5 +26,12 @@
 #elif defined(__KERNEL_NEON__)
 #  define SSE2NEON_PRECISE_MINMAX 1
+#  ifdef __clang__
+#    pragma clang diagnostic push
+#    pragma clang diagnostic ignored "-Wdouble-promotion"
+#  endif
 #  include <sse2neon.h>
+#  ifdef __clang__
+#    pragma clang diagnostic pop
+#  endif
 #endif

