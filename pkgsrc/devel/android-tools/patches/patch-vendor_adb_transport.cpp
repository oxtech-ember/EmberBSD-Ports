$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/adb/transport.cpp.orig
+++ vendor/adb/transport.cpp
@@ -1687,6 +1687,7 @@
     register_transport(t);
 }
 
+#if !defined(__NetBSD__)
 void register_usb_transport(usb_handle* usb, const char* serial, const char* devpath,
                             unsigned writeable) {
     atransport* t = new atransport(kTransportUsb, writeable ? kCsOffline : kCsNoPerm);
@@ -1711,6 +1712,7 @@
 }
 
 // This should only be used for transports with connection_state == kCsNoPerm.
+#endif
 void unregister_usb_transport(usb_handle* usb) {
     std::lock_guard<std::recursive_mutex> lock(transport_lock);
     transport_list.remove_if([usb](atransport* t) {
