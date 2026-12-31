$NetBSD$

Load the same libusb and libmtp extensions that we build on NetBSD.

--- src/calibre/constants.py.orig
+++ src/calibre/constants.py
@@ -305,7 +305,7 @@
             extra = ('winutil', 'wpd', 'winfonts', 'wintoast')
         elif ismacos:
             extra = ('usbobserver', 'cocoa', 'libusb', 'libmtp')
-        elif isfreebsd or ishaiku or islinux:
+        elif isfreebsd or ishaiku or islinux or isnetbsd:
             extra = ('libusb', 'libmtp')
         else:
             extra = ()
