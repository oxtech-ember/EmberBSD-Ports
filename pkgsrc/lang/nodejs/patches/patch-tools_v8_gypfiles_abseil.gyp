$NetBSD$

Declare CoreFoundation as a Darwin link dependency through static libraries.
Do not pass framework linker arguments to the static archive tool.
Origin: EmberBSD (AI-assisted), not submitted upstream.

--- tools/v8_gypfiles/abseil.gyp.orig
+++ tools/v8_gypfiles/abseil.gyp
@@ -12,9 +12,6 @@
         'include_dirs': [
           '<(ABSEIL_ROOT)',
         ],
-        'xcode_settings': {
-          'OTHER_LDFLAGS': ['-framework CoreFoundation'],
-        },
       },
       'include_dirs': [
         '<(ABSEIL_ROOT)',
@@ -371,6 +368,11 @@
         '<(ABSEIL_ROOT)/absl/utility/utility.h',
       ],
       'conditions': [
+        ['OS == "mac"', {
+          'link_settings': {
+            'libraries': ['CoreFoundation.framework'],
+          },
+        }],
         ['OS=="win"', {
           'sources': [
             '<(ABSEIL_ROOT)/absl/time/internal/cctz/src/time_zone_name_win.h',
