$NetBSD$

Use the host interpreter for the C++ generator and omit Python target bindings.
Origin: EmberBSD contributors (AI-assisted).

--- generate_parameter_library_py/setup.py.orig
+++ generate_parameter_library_py/setup.py
@@ -88,7 +88,6 @@
         'typeguard',
         'jinja2',
         'pyyaml',
-        'generate_parameter_library_runtime_py',
     ],
     package_data={
         '': [
@@ -147,7 +146,5 @@
     entry_points={
         'console_scripts': [
             'generate_parameter_library_cpp = generate_parameter_library_py.generate_cpp_header:main',
-            'generate_parameter_library_python = generate_parameter_library_py.generate_python_module:main',
             'generate_parameter_library_markdown = generate_parameter_library_py.generate_markdown:main',
-            'generate_parameter_library_validate = generate_parameter_library_py.validate_config:main',
         ],
