$NetBSD$

Build the CoreVideo rectangle texture shaders only for macOS OpenGL.
iOS uses ordinary two-dimensional textures even with OpenGL ES.

--- src/multimedia/darwin/qavfhelpers.mm.orig
+++ src/multimedia/darwin/qavfhelpers.mm
@@ -70,6 +70,7 @@
 {
     auto cvPixelFormat = CVPixelBufferGetPixelFormatType(buffer);
     auto pixelFormat = fromCVPixelFormat(cvPixelFormat);
+#ifdef Q_OS_MACOS
     if (openGL) {
         if (cvPixelFormat == kCVPixelFormatType_32BGRA)
             pixelFormat = QVideoFrameFormat::Format_SamplerRect;
@@ -77,6 +78,9 @@
             qWarning() << "Accelerated macOS OpenGL video supports BGRA only, got CV pixel format"
                        << cvPixelFormat;
     }
+#else
+    Q_UNUSED(openGL);
+#endif
 
     size_t width = CVPixelBufferGetWidth(buffer);
     size_t height = CVPixelBufferGetHeight(buffer);
