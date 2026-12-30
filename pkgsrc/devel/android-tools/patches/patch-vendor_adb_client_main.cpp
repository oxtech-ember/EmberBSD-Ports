$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/adb/client/main.cpp.orig
+++ vendor/adb/client/main.cpp
@@ -72,11 +72,13 @@
     //   3. usb_cleanup, to tear down the USB stack.
     close_smartsockets();
     kick_all_transports();
+#if !defined(__NetBSD__)
     if (libadbusbconnection::is_enabled()) {
         libadbusbconnection::cleanup();
     } else {
         usb_cleanup();
     }
+#endif
 }
 
 static void intentionally_leak() {
@@ -143,6 +145,9 @@
 #endif
 
     if (is_usb_enabled()) {
+#if defined(__NetBSD__)
+        libusb::usb_init();
+#else
         if (is_libusb_enabled()) {
             libusb::usb_init();
         } else {
@@ -152,6 +157,7 @@
                 usb_init();
             }
         }
+#endif
     } else {
         adb_notify_device_scan_complete();
     }
