$NetBSD$

Allow explicitly selected desktop OpenGL shaders to use OpenGL SPIR-V input semantics.
Do not emit OpenGL SPIR-V in Vulkan output slots.

--- tools/qsb/qsb.cpp.orig
+++ tools/qsb/qsb.cpp
@@ -578,6 +578,9 @@
                                   QObject::tr("Comma separated list of GLSL versions to generate. (for example, \"100 es,120,330\")"),
                                   QObject::tr("versions"));
     cmdLineParser.addOption(glslOption);
+    QCommandLineOption openGLInputOption("opengl-only",
+        QObject::tr("Use OpenGL input semantics and emit only desktop GLSL. Use with --glsl."));
+    cmdLineParser.addOption(openGLInputOption);
     QCommandLineOption hlslOption("hlsl",
                                   QObject::tr("Comma separated list of HLSL (Shader Model) versions to generate. F.ex. 50 is 5.0, 51 is 5.1."),
                                   QObject::tr("versions"));
@@ -762,6 +765,9 @@
         baker.setPerTargetCompilation(cmdLineParser.isSet(perTargetCompileOption));
 
         QShaderBaker::SpirvOptions spirvOptions;
+        const bool openGLOnly = cmdLineParser.isSet(openGLInputOption);
+        if (openGLOnly)
+            spirvOptions |= QShaderBaker::SpirvOption::OpenGLInput;
         // We either want full debug info, or none at all (so no variable names
         // either - that too can be stripped after the SPIRV-Cross stage).
         if (cmdLineParser.isSet(debugInfoOption))
@@ -810,7 +816,8 @@
 
         QList<QShaderBaker::GeneratedShader> genShaders;
 
-        genShaders << std::make_pair(QShader::SpirvShader, QShaderVersion(100));
+        if (!openGLOnly)
+            genShaders << std::make_pair(QShader::SpirvShader, QShaderVersion(100));
 
         if (cmdLineParser.isSet(glslOption)) {
             const QStringList versions = cmdLineParser.value(glslOption).trimmed().split(',');
