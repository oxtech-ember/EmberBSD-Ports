$NetBSD$

Use the shared GLEW loader and initialize it with a current GL context.
Origin: EmberBSD (AI-assisted).

--- src/openglExt.h.orig
+++ src/openglExt.h
@@ -25,19 +25,14 @@
 #define __OpenCSG__opengl_ext_h__

-#if 0 // OpenGL extension checking via GLEW. This is
-      // what was used up to OpenCSG 1.5.1 (without
-      // this funny #define, of course). GLEW has its
-      // problems. On Linux, it often links against
-      // GLX which may be not available on Wayland systems.
-
+#if defined(OPENCSG_USE_GLEW)
 #include <GL/glew.h>

 #define OPENCSG_HAS_EXT(name) GLEW_ ## name

-inline void initExtensionLibrary()
-{
-    // implemented empty for historic reasons. In the past, it was
-    // expected that glewInit() was called from the external
-    // application.
+namespace OpenCSG {
+    inline void initExtensionLibrary()
+    {
+        glewInit();
+    }
 }

