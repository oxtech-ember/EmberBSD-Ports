$NetBSD$

Keep FFmpeg CPU detection consistent with the NetBSD headers for all architectures.

--- src/3rdparty/chromium/third_party/ffmpeg/libavutil/cpu_internal.h.orig
+++ src/3rdparty/chromium/third_party/ffmpeg/libavutil/cpu_internal.h
@@ -20,6 +20,13 @@
 #define AVUTIL_CPU_INTERNAL_H
 
 #include "config.h"
+
+// Chromium selects its Linux config on NetBSD. Both the common and the
+// architecture-specific CPU probes need the same feature selection.
+#ifdef __NetBSD__
+#undef HAVE_GETAUXVAL
+#define HAVE_GETAUXVAL 0
+#endif
 
 #include "cpu.h"
 
