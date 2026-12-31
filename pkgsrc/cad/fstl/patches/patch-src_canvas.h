$NetBSD$

Use Qt 6 and its separate OpenGL widgets module.

--- src/canvas.h.orig
+++ src/canvas.h
@@ -5,4 +5,5 @@
 #include <QSurfaceFormat>
 #include <QtOpenGL>
+#include <QOpenGLWidget>
 
 class GLMesh;
