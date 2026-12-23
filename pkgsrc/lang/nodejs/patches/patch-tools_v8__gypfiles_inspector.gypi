$NetBSD$

Use the common inspector protocol source for V8.
Origin: EmberBSD (AI-assisted); Node upstream adapter retained.

--- tools/v8_gypfiles/inspector.gypi.orig
+++ tools/v8_gypfiles/inspector.gypi
@@ -4,7 +4,7 @@
 
 {
   'variables': {
-    'inspector_protocol_path': '<(V8_ROOT)/third_party/inspector_protocol',
+    'inspector_protocol_path': '<(v8_inspector_protocol_root)',
     'inspector_protocol_files': [
       '<(inspector_protocol_path)/lib/Forward_h.template',
       '<(inspector_protocol_path)/lib/Object_cpp.template',
