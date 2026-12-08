$NetBSD$

Allow explicitly selected desktop OpenGL shaders to use OpenGL SPIR-V input semantics.
Do not emit OpenGL SPIR-V in Vulkan output slots.

--- src/shadertools/qshaderbaker.cpp.orig
+++ src/shadertools/qshaderbaker.cpp
@@ -10,6 +10,8 @@
 #include <QFile>
 #include <QDebug>
 #include <QMap>
+
+#include <algorithm>
 
 QT_BEGIN_NAMESPACE
 
@@ -510,6 +512,7 @@
     \enum QShaderBaker::SpirvOption
     \value GenerateFullDebugInfo Generate and store additional debug information in the SPIR-V binary.
     \value StripDebugAndVarInfo Strip all debug and variable name information from the SPIR-V binary.
+    \value OpenGLInput Use OpenGL semantics for an intermediate SPIR-V binary. Output requires desktop GLSL.
  */
 
 /*!
@@ -550,6 +553,9 @@
     QSpirvCompiler::Flags flags;
     if (spirvOptions.testFlag(QShaderBaker::SpirvOption::GenerateFullDebugInfo))
         flags |= QSpirvCompiler::FullDebugInfo;
+
+    if (spirvOptions.testFlag(QShaderBaker::SpirvOption::OpenGLInput))
+        flags |= QSpirvCompiler::OpenGLInput;
 
     compiler.setFlags(flags);
     const QByteArray spirvBin = compiler.compileToSpirv();
@@ -623,6 +629,18 @@
     if (d->source.isEmpty()) {
         d->errorMessage = QLatin1String("QShaderBaker: No source specified");
         return QShader();
+    }
+
+    if (d->spirvOptions.testFlag(SpirvOption::OpenGLInput)) {
+        const auto desktopGlsl = [](const GeneratedShader &shader) {
+            return shader.first == QShader::GlslShader
+                && !shader.second.flags().testFlag(QShaderVersion::GlslEs);
+        };
+        if (d->reqVersions.isEmpty()
+                || !std::all_of(d->reqVersions.cbegin(), d->reqVersions.cend(), desktopGlsl)) {
+            d->errorMessage = QLatin1String("OpenGL input requires desktop GLSL output only");
+            return QShader();
+        }
     }
 
     d->compiler.setSourceString(d->source, d->stage, d->sourceFileName);
