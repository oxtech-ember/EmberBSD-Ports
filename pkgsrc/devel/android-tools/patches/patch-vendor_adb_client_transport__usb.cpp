$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/adb/client/transport_usb.cpp.orig
+++ vendor/adb/client/transport_usb.cpp
@@ -29,6 +29,7 @@
 
 #include "adb.h"
 
+#if !defined(__NetBSD__)
 #if defined(__APPLE__)
 #define CHECK_PACKET_OVERFLOW 0
 #else
@@ -168,6 +169,7 @@
     t->SetUsbHandle(h);
 }
 
+#endif
 bool is_adb_interface(int usb_class, int usb_subclass, int usb_protocol) {
     // ADB over gadget mode and DbC use the same ADB protocol.
     if (usb_protocol == ADB_PROTOCOL && ((usb_class == ADB_CLASS && usb_subclass == ADB_SUBCLASS) ||
@@ -178,10 +180,14 @@
 }
 
 bool is_libusb_enabled() {
+#if defined(__NetBSD__)
+    return true;
+#else
     bool enable = false;
     char* env = getenv("ADB_LIBUSB");
     if (env) {
         enable = (strcmp(env, "1") == 0);
     }
     return enable;
+#endif
 }
