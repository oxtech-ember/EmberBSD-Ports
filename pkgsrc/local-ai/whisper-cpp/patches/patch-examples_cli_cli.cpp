$NetBSD$

Report output stream errors through the existing input failure status.
Check open, write, flush, and close errors for every selected format.
Let the shared output factory close the karaoke stream too.

--- examples/cli/cli.cpp.orig
+++ examples/cli/cli.cpp
@@ -1175,6 +1175,18 @@
                 out = &fout;
                 return true;
             }
+
+            void close(const char * function) {
+                out->flush();
+                if (!is_stdout) {
+                    fout.close();
+                }
+                if (out->fail()) {
+                    fprintf(stderr, "%s: failed to write '%s'\n", function,
+                            is_stdout ? "standard output" : fname_out.c_str());
+                    failed = true;
+                }
+            }
         } fout_factory{f < (int) params.fname_out.size() ? params.fname_out[f] : "", fname_inp, params};
 
         std::vector<float> pcmf32;               // mono-channel F32 PCM
@@ -1343,7 +1355,7 @@
             // macros to stringify function name
 #define output_func(func, ext, param, ...) if (param && fout_factory.open(ext, #func)) {\
     func(ctx, *fout_factory.out, params, __VA_ARGS__); \
-    fout_factory.out->flush(); \
+    fout_factory.close(#func); \
 }
 #define output_ext(ext, ...) output_func(output_##ext, "." #ext, params.output_##ext, __VA_ARGS__)
 
