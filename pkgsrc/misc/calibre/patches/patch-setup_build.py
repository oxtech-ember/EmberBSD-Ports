$NetBSD$

Generate extensions for the target Python and Qt, using the allocated jobs.

--- setup/build.py.orig
+++ setup/build.py
@@ -19,7 +19,8 @@
 
 from setup import SRC, Command, isbsd, isfreebsd, ishaiku, islinux, ismacos, iswindows
 
-isunix = islinux or ismacos or isbsd or ishaiku
+target_netbsd = os.environ.get('CALIBRE_TARGET_PLATFORM') == 'netbsd'
+isunix = islinux or ismacos or isbsd or ishaiku or target_netbsd
 
 py_lib = os.path.join(sys.base_prefix, 'libs', 'python{}{}.lib'.format(*sys.version_info[:2]))
 
@@ -120,7 +121,7 @@
         if islinux and only == cross_compile_for:
             return True
         only = set(only.split())
-        q = set(filter(lambda x: globals()['is' + x], ['bsd', 'freebsd', 'haiku', 'linux', 'macos', 'windows']))
+        q = {'netbsd'} if target_netbsd else set(filter(lambda x: globals()['is' + x], ['bsd', 'freebsd', 'haiku', 'linux', 'macos', 'windows']))
         return len(q.intersection(only)) > 0
     return True
 
@@ -131,7 +132,9 @@
     kw = {}
     name = ext.pop('name')
     get_key = 'linux_'
-    if iswindows:
+    if target_netbsd:
+        get_key = 'bsd_'
+    elif iswindows:
         get_key = 'windows_'
     elif ismacos:
         get_key = 'macos_'
@@ -187,7 +190,7 @@
     return sorted(frozenset(filter(None, map(gp, sorted(ans)))))
 
 
-is_macos_universal_build = ismacos and 'universal2' in sysconfig.get_platform()
+is_macos_universal_build = ismacos and not target_netbsd and 'universal2' in sysconfig.get_platform()
 
 
 def basic_windows_flags(debug=False):
@@ -273,14 +276,15 @@
         if sanitize:
             cflags.append('-fsanitize=address')
 
-    if islinux:
+    if islinux and not target_netbsd:
         cflags.append('-pthread')
         if sys.stdout.isatty():
             base_cflags.append('-fdiagnostics-color=always')
             cflags.append('-fdiagnostics-color=always')
         ldflags.append('-shared')
 
-    if isbsd:
+    if isbsd or target_netbsd:
+        platform_name = 'netbsd' if target_netbsd else platform_name
         cflags.append('-pthread')
         ldflags.append('-shared')
 
@@ -288,7 +292,10 @@
         cflags.append('-lpthread')
         ldflags.append('-shared')
 
-    if islinux or isbsd or ishaiku:
+    if target_netbsd:
+        cflags.extend('-I' + x for x in os.environ.get('CALIBRE_PYTHON_INCLUDE_DIRS', '').split(os.pathsep) if x)
+        ldflags.extend(shlex.split(os.environ.get('CALIBRE_PYTHON_LDFLAGS', '')))
+    elif islinux or isbsd or ishaiku:
         cflags.extend('-I' + x for x in get_python_include_paths())
         ldlib = sysconfig.get_config_var('LIBDIR')
         if ldlib:
@@ -298,7 +305,7 @@
             ldflags += ['-lpython' + ldlib + sys.abiflags]
         ldflags += (sysconfig.get_config_var('LINKFORSHARED') or '').split()
 
-    if ismacos:
+    if ismacos and not target_netbsd:
         platform_name = 'macos'
         if is_macos_universal_build:
             cflags.extend(['-arch', 'x86_64', '-arch', 'arm64'])
@@ -670,7 +677,7 @@
         ])
         others = a(['calibre/headless/headless.json'])
         target = self.dest('headless', self.env)
-        if not ismacos:
+        if target_netbsd or not ismacos:
             target = target.replace('headless', 'libheadless')
         if not self.newer(target, headers + sources + others):
             return
@@ -694,7 +701,7 @@
             f.seek(0), f.truncate()
             f.write(raw)
         bdir = os.path.join(bdir, 'build')
-        cmd = [CMAKE]
+        cmd = [CMAKE, *shlex.split(os.environ.get('CMAKE_ARGS', ''))]
         if is_macos_universal_build:
             cmd += ['-DCMAKE_OSX_ARCHITECTURES=x86_64;arm64']
         if sw and os.path.exists(os.path.join(sw, 'qt')):
@@ -704,7 +711,7 @@
         os.chdir(bdir)
         try:
             self.check_call(cmd + ['-S', sdir])
-            self.check_call([self.env.make] + [f'-j{cpu_count or 1}'])
+            self.check_call([self.env.make] + [f"-j{os.environ.get('CALIBRE_BUILD_JOBS', cpu_count or 1)}"])
         finally:
             os.chdir(cwd)
         os.rename(self.j(bdir, 'libheadless.so'), target)
@@ -720,6 +727,18 @@
         sip_include_dirs = ''
         if bdir := pyqt_bindings_dir():
             sip_include_dirs = f'sip-include-dirs = [{json.dumps(bdir)}]'
+        target_python = ''
+        if target_netbsd:
+            inc = os.environ['CALIBRE_PYTHON_INCLUDE_DIRS']
+            lib = os.environ['CALIBRE_PYTHON_LIB_DIR']
+            version = f'{sys.version_info.major}.{sys.version_info.minor}'
+            target_python = f"""
+py-platform = "netbsd"
+py-include-dir = {json.dumps(inc)}
+py-pylib-dir = {json.dumps(lib)}
+py-pylib-lib = "python{version}"
+py-pylib-shlib = "libpython{version}.so"
+"""
         sipf = ext.sip_files[0]
         needs_exceptions = 'true' if ext.needs_exceptions else 'false'
         with open(os.path.join(src_dir, 'pyproject.toml'), 'w') as f:
@@ -735,6 +754,7 @@
 sip-files-dir = "."
 {abi_version}
 {sip_include_dirs}
+{target_python}
 
 [project]
 name = "{ext.name}"
@@ -788,7 +808,7 @@
             env = os.environ.copy()
             if is_macos_universal_build:
                 env['ARCHS'] = 'x86_64 arm64'
-            self.check_call([self.env.make] + ([] if iswindows else [f'-j{os.cpu_count() or 1}']), env=env)
+            self.check_call([self.env.make] + ([] if iswindows else [f"-j{os.environ.get('CALIBRE_BUILD_JOBS', os.cpu_count() or 1)}"]), env=env)
             e = 'pyd' if iswindows else 'so'
             m = glob.glob(f'{ext.name}/{ext.name}.*{e}')
             if not m:
