$NetBSD$

Use the installed glslang header layout.

--- libshaderc_util/src/compiler.cc.orig
+++ libshaderc_util/src/compiler.cc
@@ -23,3 +23,3 @@
 
-#include "SPIRV/GlslangToSpv.h"
+#include <glslang/SPIRV/GlslangToSpv.h>
 #include "libshaderc_util/format.h"
