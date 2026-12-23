$NetBSD$

Build the common CRDTP sources using the Node GYP adapter.
Origin: EmberBSD (AI-assisted); Node upstream adapter retained.

--- /dev/null
+++ tools/inspector_protocol.gyp
@@ -0,0 +1,42 @@
+{
+  'variables': {
+    'crdtp_sources': [
+      '<(inspector_protocol_root)/crdtp/cbor.cc',
+      '<(inspector_protocol_root)/crdtp/cbor.h',
+      '<(inspector_protocol_root)/crdtp/dispatch.cc',
+      '<(inspector_protocol_root)/crdtp/dispatch.h',
+      '<(inspector_protocol_root)/crdtp/error_support.cc',
+      '<(inspector_protocol_root)/crdtp/error_support.h',
+      '<(inspector_protocol_root)/crdtp/export.h',
+      '<(inspector_protocol_root)/crdtp/find_by_first.h',
+      '<(inspector_protocol_root)/crdtp/frontend_channel.h',
+      '<(inspector_protocol_root)/crdtp/json.cc',
+      '<(inspector_protocol_root)/crdtp/json.h',
+      '<(inspector_protocol_root)/crdtp/json_platform.cc',
+      '<(inspector_protocol_root)/crdtp/json_platform.h',
+      '<(inspector_protocol_root)/crdtp/parser_handler.h',
+      '<(inspector_protocol_root)/crdtp/protocol_core.cc',
+      '<(inspector_protocol_root)/crdtp/protocol_core.h',
+      '<(inspector_protocol_root)/crdtp/serializable.cc',
+      '<(inspector_protocol_root)/crdtp/serializable.h',
+      '<(inspector_protocol_root)/crdtp/span.cc',
+      '<(inspector_protocol_root)/crdtp/span.h',
+      '<(inspector_protocol_root)/crdtp/status.cc',
+      '<(inspector_protocol_root)/crdtp/status.h',
+    ]
+  },
+  'targets': [
+    {
+      'target_name': 'crdtp',
+      'type': 'static_library',
+      'include_dirs': [ '<(inspector_protocol_root)' ],
+      'direct_dependent_settings': {
+        # Use like `#include "crdtp/json.h"`
+        'include_dirs': [ '<(inspector_protocol_root)' ],
+      },
+      'sources': [
+        '<@(crdtp_sources)',
+      ],
+    },
+  ]
+}
