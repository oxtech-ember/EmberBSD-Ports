$NetBSD: patch-media_ffvpx_libavutil_arm_bswap.h,v 1.4 2026/01/19 12:06:04 ryoon Exp $

Use the target arm/bswap.h after the Firefox include directory.
Keep the target sysroot in cross builds.

--- media/ffvpx/libavutil/arm/bswap.h.orig
+++ media/ffvpx/libavutil/arm/bswap.h
@@ -16,12 +16,18 @@
  * Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA
  */
 
+#if defined(__NetBSD__)
+#include_next <arm/bswap.h>
+#endif
+
 #ifndef AVUTIL_ARM_BSWAP_H
 #define AVUTIL_ARM_BSWAP_H
 
 #include <stdint.h>
 #include "config.h"
 #include "libavutil/attributes.h"
+
+#ifndef __aarch64__
 
 #ifdef __ARMCC_VERSION
 
@@ -47,4 +53,6 @@
 #endif
 #endif /* __ARMCC_VERSION */
 
+#endif /* __aarch64__ */
+
 #endif /* AVUTIL_ARM_BSWAP_H */
