$NetBSD$

Declare pid_t where the desktop source record uses it.

--- third_party/libwebrtc/modules/desktop_capture/desktop_capturer.h.orig
+++ third_party/libwebrtc/modules/desktop_capture/desktop_capturer.h
@@ -10,6 +10,8 @@
 
 #ifndef MODULES_DESKTOP_CAPTURE_DESKTOP_CAPTURER_H_
 #define MODULES_DESKTOP_CAPTURE_DESKTOP_CAPTURER_H_
+
+#include <sys/types.h>
 
 #include <cstddef>
 #include <cstdint>
