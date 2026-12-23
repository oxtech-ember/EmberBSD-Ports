$NetBSD$

Use the common inspector protocol source for Node.
Origin: EmberBSD (AI-assisted); Node upstream adapter retained.

--- node.gyp.orig
+++ node.gyp
@@ -1417,7 +1417,7 @@
             '<(SHARED_INTERMEDIATE_DIR)/src', # for inspector
           ],
           'dependencies': [
-            'deps/inspector_protocol/inspector_protocol.gyp:crdtp',
+            'tools/inspector_protocol.gyp:crdtp',
           ],
         }, {
            'defines': [
