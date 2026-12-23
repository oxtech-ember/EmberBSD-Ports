$NetBSD$

Include the standard declaration for std::abort.

--- third_party/llama.cpp/src/llama-model-loader.h.orig
+++ third_party/llama.cpp/src/llama-model-loader.h
@@ -10,6 +10,7 @@
 #include "ggml-cpp.h"
 
 #include <cstddef>
+#include <cstdlib>
 #include <cstring>
 #include <map>
 #include <stdexcept>
