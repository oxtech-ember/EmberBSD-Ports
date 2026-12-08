$NetBSD$

Allow explicitly selected desktop OpenGL shaders to use OpenGL SPIR-V input semantics.
Do not emit OpenGL SPIR-V in Vulkan output slots.

--- src/shadertools/qspirvcompiler_p.h.orig
+++ src/shadertools/qspirvcompiler_p.h
@@ -34,7 +34,8 @@
 
     enum Flag {
         RewriteToMakeBatchableForSG = 0x01,
-        FullDebugInfo = 0x02
+        FullDebugInfo = 0x02,
+        OpenGLInput = 0x04
     };
     Q_DECLARE_FLAGS(Flags, Flag)
 
