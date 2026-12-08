$NetBSD$

# Origin: EmberBSD (AI-assisted).
Accept complete WebP images shorter than the feature probe.

--- src/plugins/imageformats/webp/qwebphandler.cpp.orig
+++ src/plugins/imageformats/webp/qwebphandler.cpp
@@ -73,7 +73,9 @@
     QWebpHandler *that = const_cast<QWebpHandler *>(this);
     const int headerBytesNeeded = sizeof(WebPBitstreamFeatures);
     QByteArray header = device()->peek(headerBytesNeeded);
-    if (header.size() < headerBytesNeeded)
+    // Small lossless files can be shorter than the feature probe. The RIFF
+    // header supplies the size field; WebPGetFeatures checks the bytes available.
+    if (header.size() < riffHeaderSize)
         return false;
 
     // We do no random access during decoding, just a readAll() of the whole image file. So if
