$NetBSD$

Include the standard declaration for std::getenv.

--- third_party/llama.cpp/ggml/src/ggml-backend-reg.cpp.orig
+++ third_party/llama.cpp/ggml/src/ggml-backend-reg.cpp
@@ -3,6 +3,7 @@
 #include "ggml-backend-dl.h"
 #include "ggml-impl.h"
 #include <algorithm>
+#include <cstdlib>
 #include <cstring>
 // #include <filesystem>
 #include <memory>
