$NetBSD$

Retain NetBSD ARM libraries; use shared V8 and inspector build inputs.
Origin: pkgsrc Node; source identity and inspector wiring by EmberBSD.

--- tools/v8_gypfiles/v8.gyp.orig
+++ tools/v8_gypfiles/v8.gyp
@@ -10,6 +10,10 @@
     'v8_embed_script%': "",
     'mksnapshot_exec': '<(PRODUCT_DIR)/<(EXECUTABLE_PREFIX)mksnapshot<(EXECUTABLE_SUFFIX)',
     'v8_os_page_size%': 0,
+    'ember_v8_host_binding_record%': '',
+    'ember_v8_target_binding_record%': '',
+    'ember_v8_host_driver_mode%': 'wrapper',
+    'ember_zlib_source%': '',
     'generate_bytecode_output_root': '<(SHARED_INTERMEDIATE_DIR)/generate-bytecode-output-root',
     'generate_bytecode_builtins_list_output': '<(generate_bytecode_output_root)/builtins-generated/bytecodes-builtins-list.h',
     'torque_files': ['<!@pymod_do_main(GN-scraper "<(V8_ROOT)/BUILD.gn"  "torque_files = ")'],
@@ -18,9 +22,7 @@
     'torque_files_replaced': ['<!@pymod_do_main(ForEachReplace ".tq" "-tq" <@(torque_files_without_v8_root))'],
     'torque_outputs_csa_cc': ['<!@pymod_do_main(ForEachFormat "<(SHARED_INTERMEDIATE_DIR)/torque-generated/%s-csa.cc" <@(torque_files_replaced))'],
     'torque_outputs_csa_h': ['<!@pymod_do_main(ForEachFormat "<(SHARED_INTERMEDIATE_DIR)/torque-generated/%s-csa.h" <@(torque_files_replaced))'],
-    'torque_outputs_inl_inc': ['<!@pymod_do_main(ForEachFormat "<(SHARED_INTERMEDIATE_DIR)/torque-generated/%s-inl.inc" <@(torque_files_replaced))'],
     'torque_outputs_cc': ['<!@pymod_do_main(ForEachFormat "<(SHARED_INTERMEDIATE_DIR)/torque-generated/%s.cc" <@(torque_files_replaced))'],
-    'torque_outputs_inc': ['<!@pymod_do_main(ForEachFormat "<(SHARED_INTERMEDIATE_DIR)/torque-generated/%s.inc" <@(torque_files_replaced))'],
     'conditions': [
       ['v8_enable_i18n_support==1', {
         'torque_files': [
@@ -42,7 +44,9 @@
   },
   'includes': ['toolchain.gypi', 'features.gypi'],
   'target_defaults': {
+    'gyp_generated_order_only': ['$(obj).$(TOOLSET)/v8-metagen/metagen/instance-types.stamp'],
     'include_dirs': [
+      '$(obj).$(TOOLSET)/v8-metagen',
       '<(V8_ROOT)',
       '<(V8_ROOT)/include',
     ],
@@ -129,31 +133,24 @@
             '<@(torque_files)',
           ],
           'outputs': [
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/bit-fields.h",
+            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/bit-field-asserts.cc",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/builtin-definitions.h",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-debug-readers.cc",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-debug-readers.h",
+            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/debug-reader-classes-list.h",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-forward-declarations.h",
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-verifiers.cc",
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-verifiers.h",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/csa-types.h",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/debug-macros.cc",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/debug-macros.h",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/enum-verifiers.cc",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/exported-macros-assembler.cc",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/exported-macros-assembler.h",
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/factory.cc",
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/factory.inc",
+            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/instance-type-checker-lists.h",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/instance-types.h",
             "<(SHARED_INTERMEDIATE_DIR)/torque-generated/interface-descriptors.inc",
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/objects-body-descriptors-inl.inc",
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/objects-printer.cc",
-            "<(SHARED_INTERMEDIATE_DIR)/torque-generated/visitor-lists.h",
             '<@(torque_outputs_csa_cc)',
             '<@(torque_outputs_csa_h)',
-            '<@(torque_outputs_inl_inc)',
             '<@(torque_outputs_cc)',
-            '<@(torque_outputs_inc)',
           ],
           'action': [
             '<@(emulator)',
@@ -207,6 +204,7 @@
       ],
       'direct_dependent_settings': {
         'sources': [
+          '<(SHARED_INTERMEDIATE_DIR)/torque-generated/bit-field-asserts.cc',
           '<(SHARED_INTERMEDIATE_DIR)/torque-generated/csa-types.h',
           '<(SHARED_INTERMEDIATE_DIR)/torque-generated/enum-verifiers.cc',
           '<(SHARED_INTERMEDIATE_DIR)/torque-generated/exported-macros-assembler.cc',
@@ -231,13 +229,7 @@
       'direct_dependent_settings': {
         'sources': [
           '<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-forward-declarations.h',
-          '<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-verifiers.cc',
-          '<(SHARED_INTERMEDIATE_DIR)/torque-generated/class-verifiers.h',
-          '<(SHARED_INTERMEDIATE_DIR)/torque-generated/factory.cc',
-          '<(SHARED_INTERMEDIATE_DIR)/torque-generated/objects-printer.cc',
-          '<@(torque_outputs_inl_inc)',
           '<@(torque_outputs_cc)',
-          '<@(torque_outputs_inc)',
         ],
         'include_dirs': [
           '<(SHARED_INTERMEDIATE_DIR)',
@@ -1054,7 +1046,35 @@
       ],
     },  # v8_compiler_for_mksnapshot
     {
+      'target_name': 'v8_inspector_roll',
+      'type': 'none',
+      'toolsets': ['target'],
+      'hard_dependency': 1,
+      'variables': {
+        'v8_roll_script': '<(V8_ROOT)/third_party/inspector_protocol/roll.py',
+        'v8_source_receipt': '<(V8_ROOT)/emberbsd-prepared-source.json',
+        'inspector_source_receipt': '<(inspector_protocol_root)/emberbsd-prepared-source.json',
+      },
+      'actions': [{
+        'action_name': 'roll_shared_inspector',
+        'inputs': [
+          'ember_inspector_inputs.py',
+          '<(v8_source_receipt)',
+          '<!@pymod_do_main(ember_inspector_inputs inputs "<(v8_roll_script)" "<(inspector_protocol_root)")',
+        ],
+        'outputs': ['<(v8_inspector_protocol_root)/ember-v8-inspector-ready.json'],
+        'action': [
+          '<(python)', 'ember_inspector_inputs.py',
+          '<!pymod_do_main(ember_inspector_inputs identity "<(v8_source_receipt)" lang/v8)',
+          '<!pymod_do_main(ember_inspector_inputs identity "<(inspector_source_receipt)" devel/inspector-protocol)',
+          '<(v8_roll_script)', '<(inspector_protocol_root)', '<(v8_inspector_protocol_root)',
+          '<(v8_inspector_work_root)', '<(inspector_source_receipt)', '<(v8_inspector_sdk_source)',
+        ],
+      }],
+    },  # v8_inspector_roll
+    {
       'target_name': 'v8_inspector_headers',
+      'dependencies': ['v8_inspector_roll#target'],
       'type': 'none',
       'toolsets': ['target'],
       'hard_dependency': 1,
@@ -1095,10 +1115,11 @@
           'action': [
             '<(python)',
             '<(inspector_protocol_path)/code_generator.py',
-            '--jinja_dir', '<(V8_ROOT)/third_party',
+            '--jinja_dir', '<(inspector_jinja_root)',
             '--output_base', '<(inspector_generated_output_root)/src/inspector',
             '--config', '<(inspector_path)/inspector_protocol_config.json',
             '--config_value', 'protocol.path=<(v8_inspector_js_protocol)',
+            '--config_value', 'crdtp.dir=crdtp',
             '--inspector_protocol_dir', '<(inspector_protocol_path)',
           ],
           'message': 'Generating inspector protocol sources from protocol json',
@@ -1109,6 +1130,44 @@
       'target_name': 'v8_base_without_compiler',
       'type': 'static_library',
       'toolsets': ['host', 'target'],
+      'actions': [{
+        'action_name': 'ember_v8_metagen',
+        'gyp_action_cxxflags': 1,
+        'gyp_action_independent': 1,
+        'gyp_action_include_depfile': 1,
+        'gyp_action_companion': '$(obj).$(TOOLSET)/v8-metagen/metagen/instance-types.h',
+        'inputs': [
+          'ember_metagen.py', '<(V8_ROOT)/tools/metagen/metagen.py',
+          '<(V8_ROOT)/tools/metagen/clang_bootstrap.py',
+          '<(V8_ROOT)/tools/metagen/compile_flags.py',
+          '<(V8_ROOT)/tools/metagen/cpp_hier.py',
+          '<(V8_ROOT)/tools/metagen/extract.py',
+          '<(V8_ROOT)/tools/metagen/instance_types.py',
+          '<(V8_ROOT)/tools/metagen/harvest-driver.cc',
+          '<(V8_ROOT)/src/objects/all-objects.h',
+          '<!@pymod_do_main(ember_metagen binding-input "<(ember_v8_host_binding_record)")',
+          '<!@pymod_do_main(ember_metagen binding-input "<(ember_v8_target_binding_record)")',
+          '<(ember_v8_libclang)', '<(ember_v8_cxx_wrapper)',
+          '<(ember_v8_selected_clang)',
+          '<!@pymod_do_main(ember_metagen sdk-inputs "<(v8_inspector_sdk_source)" "<(ember_v8_host_binding_record)" "<(ember_v8_target_binding_record)")',
+          '<(ember_v8_python_bindings)/clang/cindex.py',
+          '<(ember_v8_python_bindings)/clang/__init__.py',
+          '<(ember_v8_clang_resource)/include/stddef.h',
+        ],
+        'outputs': ['$(obj).$(TOOLSET)/v8-metagen/metagen/instance-types.stamp'],
+        'action': [
+          '<(python)', 'ember_metagen.py', '<(V8_ROOT)',
+          '$(obj).$(TOOLSET)/v8-metagen/metagen/instance-types.h',
+          '$(obj).$(TOOLSET)/v8-metagen/metagen/instance-types.stamp',
+          '<(ember_v8_libclang)', '<(ember_v8_python_bindings)',
+          '<(ember_v8_clang_resource)', '$(CXX.$(TOOLSET))',
+          '<(ember_v8_cxx_wrapper)', '<(v8_inspector_sdk_source)',
+          'host=<(ember_v8_host_binding_record)', 'target=<(ember_v8_target_binding_record)',
+          '<(ember_v8_selected_clang)', '<(ember_v8_host_driver_mode)', '$(TOOLSET)',
+          '<(want_separate_host_toolset)', '$(CURDIR)',
+          '$(GYP_CXXFLAGS)', '$(CXXFLAGS.$(TOOLSET))',
+        ],
+      }],
       'dependencies': [
         'torque_generated_definitions',
         'v8_bigint',
@@ -1414,6 +1473,12 @@
         }],
         # Platforms that don't have Compare-And-Swap (CAS) support need to link atomic library
         # to implement atomic memory access.
+        # NetBSD/arm also needs -larm.
+        ['OS=="netbsd" and v8_current_cpu in ["arm"]', {
+          'link_settings': {
+            'libraries': ['-larm', ],
+          },
+        }],
         # Clang needs it for some atomic operations (https://clang.llvm.org/docs/Toolchain.html#atomics-library).
         ['(OS=="linux" and clang==1) or (v8_current_cpu in ["mips64", "mips64el", "arm", "riscv64", "loong64"])', {
           'link_settings': {
@@ -1514,6 +1579,27 @@
       ],
 
       'conditions': [
+        ['(_toolset=="host" and host_arch=="ia32") or (_toolset=="host" and host_arch=="x64") or (_toolset=="target" and target_arch=="ia32") or (_toolset=="target" and target_arch=="x64")', {
+          'sources': ['<(V8_ROOT)/src/base/cpu/cpu-x86.cc'],
+        }],
+        ['(_toolset=="host" and host_arch=="arm") or (_toolset=="host" and host_arch=="arm64") or (_toolset=="target" and target_arch=="arm") or (_toolset=="target" and target_arch=="arm64")', {
+          'sources': ['<(V8_ROOT)/src/base/cpu/cpu-arm.cc'],
+        }],
+        ['(_toolset=="host" and host_arch=="riscv64") or (_toolset=="target" and target_arch=="riscv64")', {
+          'sources': ['<(V8_ROOT)/src/base/cpu/cpu-riscv.cc'],
+        }],
+        ['(_toolset=="host" and host_arch=="loong64") or (_toolset=="target" and target_arch=="loong64")', {
+          'sources': ['<(V8_ROOT)/src/base/cpu/cpu-loong64.cc'],
+        }],
+        ['(_toolset=="host" and host_arch=="mips64") or (_toolset=="host" and host_arch=="mips64el") or (_toolset=="target" and target_arch=="mips64") or (_toolset=="target" and target_arch=="mips64el")', {
+          'sources': ['<(V8_ROOT)/src/base/cpu/cpu-mips64.cc'],
+        }],
+        ['(_toolset=="host" and host_arch=="ppc64") or (_toolset=="target" and target_arch=="ppc64")', {
+          'sources': ['<(V8_ROOT)/src/base/cpu/cpu-ppc.cc'],
+        }],
+        ['(_toolset=="host" and host_arch=="s390x") or (_toolset=="target" and target_arch=="s390x")', {
+          'sources': ['<(V8_ROOT)/src/base/cpu/cpu-s390.cc'],
+        }],
         ['is_component_build', {
           'defines': ["BUILDING_V8_BASE_SHARED"],
         }],
@@ -1772,7 +1858,7 @@
         'v8_libbase',
       ],
       'sources': [
-        '<!@pymod_do_main(GN-scraper "<(V8_ROOT)/BUILD.gn"  "\\"v8_libplatform.*?sources = ")',
+        '<!@pymod_do_main(GN-scraper "<(V8_ROOT)/BUILD.gn"  "\\"v8_libplatform\\".*?sources = ")',
       ],
       'conditions': [
         ['component=="shared_library"', {
@@ -2127,12 +2213,12 @@
       'toolsets': ['host', 'target'],
       'direct_dependent_settings': {
         'sources': [
-          '<!@pymod_do_main(GN-scraper "<(V8_ROOT)/BUILD.gn"  "v8_source_set.\\"cppgc_base.*?sources = ")',
+          '<!@pymod_do_main(GN-scraper "<(V8_ROOT)/BUILD.gn"  "v8_cluster_source_set.\\"cppgc_base.*?sources = ")',
         ],
         'conditions': [
           ['v8_use_perfetto==1', {
             'sources': [
-              '<!@pymod_do_main(GN-scraper "<(V8_ROOT)/BUILD.gn"  "v8_source_set.\\"cppgc_base.*?if .v8_use_perfetto.*?sources \\+= ")',
+              '<!@pymod_do_main(GN-scraper "<(V8_ROOT)/BUILD.gn"  "v8_cluster_source_set.\\"cppgc_base.*?if .v8_use_perfetto.*?sources \\+= ")',
             ],
           }],
         ],
@@ -2315,6 +2401,7 @@
       'variables': {
         'heapobject_files': [
           '<(SHARED_INTERMEDIATE_DIR)/torque-generated/instance-types.h',
+          '<(SHARED_INTERMEDIATE_DIR)/torque-generated/debug-reader-classes-list.h',
           '<(V8_ROOT)/src/objects/allocation-site.h',
           '<(V8_ROOT)/src/objects/allocation-site-inl.h',
           '<(V8_ROOT)/src/objects/cell.h',
@@ -2331,6 +2418,9 @@
           '<(V8_ROOT)/src/objects/casting-inl.h',
           '<(V8_ROOT)/src/objects/code.h',
           '<(V8_ROOT)/src/objects/code-inl.h',
+          '<(V8_ROOT)/src/objects/cpp-heap-external-object.h',
+          '<(V8_ROOT)/src/objects/cpp-heap-object-wrapper.h',
+          '<(V8_ROOT)/src/objects/cpp-heap-object-wrapper-inl.h',
           '<(V8_ROOT)/src/objects/data-handler.h',
           '<(V8_ROOT)/src/objects/data-handler-inl.h',
           '<(V8_ROOT)/src/objects/deoptimization-data.h',
@@ -2339,12 +2429,20 @@
           '<(V8_ROOT)/src/objects/descriptor-array-inl.h',
           '<(V8_ROOT)/src/objects/feedback-cell.h',
           '<(V8_ROOT)/src/objects/feedback-cell-inl.h',
+          '<(V8_ROOT)/src/objects/fixed-array-base.h',
+          '<(V8_ROOT)/src/objects/fixed-array-base-inl.h',
           '<(V8_ROOT)/src/objects/fixed-array.h',
           '<(V8_ROOT)/src/objects/fixed-array-inl.h',
+          '<(V8_ROOT)/src/objects/fixed-primitive-array.h',
+          '<(V8_ROOT)/src/objects/fixed-primitive-array-inl.h',
+          '<(V8_ROOT)/src/objects/hash-seed-wrapper.h',
+          '<(V8_ROOT)/src/objects/hash-seed-wrapper-inl.h',
           '<(V8_ROOT)/src/objects/heap-number.h',
           '<(V8_ROOT)/src/objects/heap-number-inl.h',
           '<(V8_ROOT)/src/objects/heap-object.h',
           '<(V8_ROOT)/src/objects/heap-object-inl.h',
+          '<(V8_ROOT)/src/objects/heap-object-field-inl.h',
+          '<(V8_ROOT)/src/objects/heap-object-set-map-inl.h',
           '<(V8_ROOT)/src/objects/instance-type.h',
           '<(V8_ROOT)/src/objects/instance-type-checker.h',
           '<(V8_ROOT)/src/objects/instance-type-inl.h',
@@ -2381,10 +2479,12 @@
           '<(V8_ROOT)/src/objects/objects-inl.h',
           '<(V8_ROOT)/src/objects/oddball.h',
           '<(V8_ROOT)/src/objects/oddball-inl.h',
+          '<(V8_ROOT)/src/objects/pod-array.h',
+          '<(V8_ROOT)/src/objects/pod-array-inl.h',
           '<(V8_ROOT)/src/objects/primitive-heap-object.h',
-          '<(V8_ROOT)/src/objects/primitive-heap-object-inl.h',
           '<(V8_ROOT)/src/objects/scope-info.h',
           '<(V8_ROOT)/src/objects/scope-info-inl.h',
+          '<(V8_ROOT)/src/objects/script.cc',
           '<(V8_ROOT)/src/objects/script.h',
           '<(V8_ROOT)/src/objects/script-inl.h',
           '<(V8_ROOT)/src/objects/shared-function-info.cc',
@@ -2398,6 +2498,7 @@
           '<(V8_ROOT)/src/objects/struct.h',
           '<(V8_ROOT)/src/objects/struct-inl.h',
           '<(V8_ROOT)/src/objects/tagged.h',
+          '<(V8_ROOT)/src/objects/union.h',
         ],
       },
       'actions': [
@@ -2425,64 +2526,85 @@
 
     {
       'target_name': 'v8_zlib',
-      'type': 'static_library',
       'toolsets': ['host', 'target'],
       'conditions': [
-        ['OS=="win"', {
+        ['node_shared_zlib=="true"', {
+          # The provider supplies zlib and the Chromium-compatible helper.
           'conditions': [
-            ['"<(target_arch)"=="arm64" and _toolset=="target"', {
-              'defines': ['CPU_NO_SIMD']
+            ['v8_enable_snapshot_compression==1', {
+              'type': 'static_library',
+              'defines': [ 'USE_SYSTEM_ZLIB' ],
+              'direct_dependent_settings': {
+                'defines': [ 'USE_SYSTEM_ZLIB' ],
+              },
+              'sources': [
+                '<(ember_zlib_source)/google/compression_utils_portable.cc',
+                '<(ember_zlib_source)/google/compression_utils_portable.h',
+              ],
             }, {
-              'defines': ['X86_WINDOWS']
-            }]
-          ]
-        }],
-      ],
-      'direct_dependent_settings': {
-        'include_dirs': [
-          '<(V8_ROOT)/third_party/zlib',
-          '<(V8_ROOT)/third_party/zlib/google',
-        ],
-      },
-      'defines': [ 'ZLIB_IMPLEMENTATION' ],
-      'include_dirs': [
-        '<(V8_ROOT)/third_party/zlib',
-        '<(V8_ROOT)/third_party/zlib/google',
-      ],
-      'sources': [
-        '<(V8_ROOT)/third_party/zlib/adler32.c',
-        '<(V8_ROOT)/third_party/zlib/chromeconf.h',
-        '<(V8_ROOT)/third_party/zlib/compress.c',
-        '<(V8_ROOT)/third_party/zlib/contrib/optimizations/insert_string.h',
-        '<(V8_ROOT)/third_party/zlib/contrib/optimizations/insert_string.h',
-        '<(V8_ROOT)/third_party/zlib/cpu_features.c',
-        '<(V8_ROOT)/third_party/zlib/cpu_features.h',
-        '<(V8_ROOT)/third_party/zlib/crc32.c',
-        '<(V8_ROOT)/third_party/zlib/crc32.h',
-        '<(V8_ROOT)/third_party/zlib/deflate.c',
-        '<(V8_ROOT)/third_party/zlib/deflate.h',
-        '<(V8_ROOT)/third_party/zlib/gzclose.c',
-        '<(V8_ROOT)/third_party/zlib/gzguts.h',
-        '<(V8_ROOT)/third_party/zlib/gzlib.c',
-        '<(V8_ROOT)/third_party/zlib/gzread.c',
-        '<(V8_ROOT)/third_party/zlib/gzwrite.c',
-        '<(V8_ROOT)/third_party/zlib/infback.c',
-        '<(V8_ROOT)/third_party/zlib/inffast.c',
-        '<(V8_ROOT)/third_party/zlib/inffast.h',
-        '<(V8_ROOT)/third_party/zlib/inffixed.h',
-        '<(V8_ROOT)/third_party/zlib/inflate.c',
-        '<(V8_ROOT)/third_party/zlib/inflate.h',
-        '<(V8_ROOT)/third_party/zlib/inftrees.c',
-        '<(V8_ROOT)/third_party/zlib/inftrees.h',
-        '<(V8_ROOT)/third_party/zlib/trees.c',
-        '<(V8_ROOT)/third_party/zlib/trees.h',
-        '<(V8_ROOT)/third_party/zlib/uncompr.c',
-        '<(V8_ROOT)/third_party/zlib/zconf.h',
-        '<(V8_ROOT)/third_party/zlib/zlib.h',
-        '<(V8_ROOT)/third_party/zlib/zutil.c',
-        '<(V8_ROOT)/third_party/zlib/zutil.h',
-        '<(V8_ROOT)/third_party/zlib/google/compression_utils_portable.cc',
-        '<(V8_ROOT)/third_party/zlib/google/compression_utils_portable.h',
+              'type': 'none',
+            }],
+          ],
+        }, {
+          'type': 'static_library',
+          'conditions': [
+            ['OS=="win"', {
+              'conditions': [
+                ['"<(target_arch)"=="arm64" and _toolset=="target"', {
+                  'defines': ['CPU_NO_SIMD']
+                }, {
+                  'defines': ['X86_WINDOWS']
+                }]
+              ]
+            }],
+          ],
+          'direct_dependent_settings': {
+            'include_dirs': [
+              '<(V8_ROOT)/third_party/zlib',
+              '<(V8_ROOT)/third_party/zlib/google',
+            ],
+          },
+          'defines': [ 'ZLIB_IMPLEMENTATION' ],
+          'include_dirs': [
+            '<(V8_ROOT)/third_party/zlib',
+            '<(V8_ROOT)/third_party/zlib/google',
+          ],
+          'sources': [
+            '<(V8_ROOT)/third_party/zlib/adler32.c',
+            '<(V8_ROOT)/third_party/zlib/chromeconf.h',
+            '<(V8_ROOT)/third_party/zlib/compress.c',
+            '<(V8_ROOT)/third_party/zlib/contrib/optimizations/insert_string.h',
+            '<(V8_ROOT)/third_party/zlib/contrib/optimizations/insert_string.h',
+            '<(V8_ROOT)/third_party/zlib/cpu_features.c',
+            '<(V8_ROOT)/third_party/zlib/cpu_features.h',
+            '<(V8_ROOT)/third_party/zlib/crc32.c',
+            '<(V8_ROOT)/third_party/zlib/crc32.h',
+            '<(V8_ROOT)/third_party/zlib/deflate.c',
+            '<(V8_ROOT)/third_party/zlib/deflate.h',
+            '<(V8_ROOT)/third_party/zlib/gzclose.c',
+            '<(V8_ROOT)/third_party/zlib/gzguts.h',
+            '<(V8_ROOT)/third_party/zlib/gzlib.c',
+            '<(V8_ROOT)/third_party/zlib/gzread.c',
+            '<(V8_ROOT)/third_party/zlib/gzwrite.c',
+            '<(V8_ROOT)/third_party/zlib/infback.c',
+            '<(V8_ROOT)/third_party/zlib/inffast.c',
+            '<(V8_ROOT)/third_party/zlib/inffast.h',
+            '<(V8_ROOT)/third_party/zlib/inffixed.h',
+            '<(V8_ROOT)/third_party/zlib/inflate.c',
+            '<(V8_ROOT)/third_party/zlib/inflate.h',
+            '<(V8_ROOT)/third_party/zlib/inftrees.c',
+            '<(V8_ROOT)/third_party/zlib/inftrees.h',
+            '<(V8_ROOT)/third_party/zlib/trees.c',
+            '<(V8_ROOT)/third_party/zlib/trees.h',
+            '<(V8_ROOT)/third_party/zlib/uncompr.c',
+            '<(V8_ROOT)/third_party/zlib/zconf.h',
+            '<(V8_ROOT)/third_party/zlib/zlib.h',
+            '<(V8_ROOT)/third_party/zlib/zutil.c',
+            '<(V8_ROOT)/third_party/zlib/zutil.h',
+            '<(V8_ROOT)/third_party/zlib/google/compression_utils_portable.cc',
+            '<(V8_ROOT)/third_party/zlib/google/compression_utils_portable.h',
+          ],
+        }],
       ],
     },  # v8_zlib
     {
