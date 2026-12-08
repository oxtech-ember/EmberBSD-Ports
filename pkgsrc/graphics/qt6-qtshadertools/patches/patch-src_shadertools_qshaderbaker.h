$NetBSD$

Allow explicitly selected desktop OpenGL shaders to use OpenGL SPIR-V input semantics.
Do not emit OpenGL SPIR-V in Vulkan output slots.

--- src/shadertools/qshaderbaker.h.orig
+++ src/shadertools/qshaderbaker.h
@@ -28,7 +28,8 @@
 public:
     enum class SpirvOption {
         GenerateFullDebugInfo = 0x01,
-        StripDebugAndVarInfo = 0x02
+        StripDebugAndVarInfo = 0x02,
+        OpenGLInput = 0x04
     };
     Q_DECLARE_FLAGS(SpirvOptions, SpirvOption)
 
