$NetBSD$

Build the CoreVideo rectangle texture shaders only for macOS OpenGL.
iOS uses ordinary two-dimensional textures even with OpenGL ES.

--- src/multimedia/video/qvideotexturehelper.cpp.orig
+++ src/multimedia/video/qvideotexturehelper.cpp
@@ -331,7 +331,7 @@
     if (fmt == QVideoFrameFormat::Format_SamplerExternalOES)
         return QStringLiteral(":/qt-project.org/multimedia/shaders/externalsampler.vert.qsb");
 #endif
-#if 1//def Q_OS_MACOS
+#if defined(Q_OS_MACOS) && QT_CONFIG(opengl)
     if (fmt == QVideoFrameFormat::Format_SamplerRect)
         return QStringLiteral(":/qt-project.org/multimedia/shaders/rectsampler.vert.qsb");
 #endif
@@ -422,7 +422,7 @@
         break;
 #endif
     case QVideoFrameFormat::Format_SamplerRect:
-#if 1//def Q_OS_MACOS
+#if defined(Q_OS_MACOS) && QT_CONFIG(opengl)
         shaderFile = QStringLiteral("rectsampler_bgra");
         break;
 #endif
