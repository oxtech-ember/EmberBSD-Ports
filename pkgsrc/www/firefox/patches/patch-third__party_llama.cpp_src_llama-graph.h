$NetBSD$

Use the declarations from cstdlib in the graph header.

--- third_party/llama.cpp/src/llama-graph.h.orig
+++ third_party/llama.cpp/src/llama-graph.h
@@ -6,6 +6,7 @@
 #include "llama-adapter.h"
 
 #include <cstdint>
+#include <cstdlib>
 #include <vector>
 #include <memory>
 #include <set>
@@ -85,8 +86,8 @@
 class llm_graph_input_i {
 public:
     llm_graph_input_i() {
-        const char * LLAMA_GRAPH_INPUT_DEBUG = getenv("LLAMA_GRAPH_INPUT_DEBUG");
-        debug = LLAMA_GRAPH_INPUT_DEBUG ? atoi(LLAMA_GRAPH_INPUT_DEBUG) : 0;
+        const char * LLAMA_GRAPH_INPUT_DEBUG = std::getenv("LLAMA_GRAPH_INPUT_DEBUG");
+        debug = LLAMA_GRAPH_INPUT_DEBUG ? std::atoi(LLAMA_GRAPH_INPUT_DEBUG) : 0;
     }
 
     virtual ~llm_graph_input_i() = default;
