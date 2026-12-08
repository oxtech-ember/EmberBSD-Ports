$NetBSD$

Allow explicitly selected desktop OpenGL shaders to use OpenGL SPIR-V input semantics.
Do not emit OpenGL SPIR-V in Vulkan output slots.

--- tools/qsb/Qt6ShaderToolsMacros.cmake.orig
+++ tools/qsb/Qt6ShaderToolsMacros.cmake
@@ -12,7 +12,8 @@
 #     Specify GLSL, HLSL, MSL to override the versions to generate.
 #         Note: follows qsb and GLSL-style version syntax, e.g. "300 es,330".
 #     Specify NOGLSL, NOHLSL, or NOMSL to skip generating a given language.
-#         SPIR-V is always generated.
+#     OPENGL_ONLY generates desktop GLSL only, using OpenGL input semantics.
+#         Otherwise, SPIR-V is always generated.
 #     Specify PRECOMPILE to trigger invoking native tools where applicable.
 #         F.ex. with HLSL enabled it passes -c to qsb which in turn runs fxc to store DXBC instead of HLSL.
 #     Specify BATCHABLE to enable generating batchable vertex shader variants.
@@ -72,7 +73,7 @@
 function(_qt_internal_add_shaders_impl target resourcename)
     cmake_parse_arguments(
         arg
-        "BATCHABLE;PRECOMPILE;PERTARGETCOMPILE;NOGLSL;NOHLSL;NOMSL;DEBUGINFO;OPTIMIZED;SILENT;QUIET;TESSELLATION;MULTIVIEW;MEDIUMP;_QT_INTERNAL"
+        "BATCHABLE;PRECOMPILE;PERTARGETCOMPILE;NOGLSL;NOHLSL;NOMSL;DEBUGINFO;OPTIMIZED;SILENT;QUIET;TESSELLATION;MULTIVIEW;MEDIUMP;OPENGL_ONLY;_QT_INTERNAL"
         "PREFIX;BASE;GLSL;HLSL;MSL;OUTPUT_TARGETS;TESSELLATION_VERTEX_COUNT;TESSELLATION_MODE;ZORDER_LOC;VIEW_COUNT"
         "FILES;ORIGINAL_FILES;OUTPUTS;DEFINES"
         ${ARGN}
@@ -149,6 +150,9 @@
         message(DEBUG "${file} -> ${output_file} exposed as :${arg_PREFIX}/${output_file}")
 
         set(qsb_args "")
+        if (arg_OPENGL_ONLY)
+            list(APPEND qsb_args "--opengl-only")
+        endif()
 
         # GL_OVR_multiview works best starting with these GLSL versions
         set(multiview_glsl "330,300es")
@@ -164,6 +168,8 @@
             elseif(OHOS)
                 # OpenHarmony is GLES-only and requires a 300es variant.
                 set(glsl_versions "100es,300es")
+            elseif (arg_OPENGL_ONLY)
+                set(glsl_versions "120,150")
             else()
                 set(glsl_versions "100es,120,150") # both 'es' and ' es' are accepted by qsb
             endif()
@@ -171,7 +177,7 @@
             list(APPEND qsb_args "${glsl_versions}")
         endif()
 
-        if (NOT arg_NOHLSL AND NOT EMSCRIPTEN)
+        if (NOT arg_OPENGL_ONLY AND NOT arg_NOHLSL AND NOT EMSCRIPTEN)
             if (arg_HLSL)
                 set(shader_model_versions "${arg_HLSL}")
             else()
@@ -181,7 +187,7 @@
             list(APPEND qsb_args "${shader_model_versions}")
         endif()
 
-        if (NOT arg_NOMSL AND NOT EMSCRIPTEN)
+        if (NOT arg_OPENGL_ONLY AND NOT arg_NOMSL AND NOT EMSCRIPTEN)
             if (arg_MSL)
                 set(metal_lang_versions "${arg_MSL}")
             else()
@@ -205,7 +211,7 @@
         endif()
 
         if (arg_PRECOMPILE)
-            if (WIN32 AND NOT arg_NOHLSL)
+            if (WIN32 AND NOT arg_OPENGL_ONLY AND NOT arg_NOHLSL)
                 list(APPEND qsb_common_args "-c")
             endif()
         endif()
