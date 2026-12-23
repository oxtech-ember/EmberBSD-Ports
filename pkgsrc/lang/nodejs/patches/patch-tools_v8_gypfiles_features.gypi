$NetBSD$

Key V8 caches to the selected Node embedder and verified V8 sources.
Origin: EmberBSD (AI-assisted).

--- tools/v8_gypfiles/features.gypi
+++ tools/v8_gypfiles/features.gypi
@@ -340,7 +340,7 @@
   'target_defaults': {
     'conditions': [
       ['v8_embedder_string!=""', {
-        'defines': ['V8_EMBEDDER_STRING="<(v8_embedder_string)"',],
+        'defines': ['V8_EMBEDDER_STRING="<(v8_embedder_string)-emberbsd.<!pymod_do_main(ember_inspector_inputs v8-embedder-fingerprint "<(V8_ROOT)/emberbsd-prepared-source.json")"',],
       }],
       ['v8_enable_disassembler==1', {
         'defines': ['ENABLE_DISASSEMBLER',],
