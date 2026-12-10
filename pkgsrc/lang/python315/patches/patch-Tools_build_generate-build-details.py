$NetBSD$

Use the declared NetBSD target platform for PEP 739 metadata.
CPython reads the target headers and target loader suffixes directly.

Origin: EmberBSD (AI-assisted).

--- Tools/build/generate-build-details.py.orig
+++ Tools/build/generate-build-details.py
@@ -135,6 +135,8 @@
         + sysconfig.get_config_var('EXE'),
     )
     data['platform'] = sysconfig.get_platform()
+    if '_PYTHON_HOST_PLATFORM' in os.environ and data['platform'].startswith('netbsd'):
+        data['platform'] = os.environ['PYTHON_BUILD_DETAILS_PLATFORM']
 
     version_info = get_version_info()
     data['language']['version'] = sysconfig.get_python_version()
