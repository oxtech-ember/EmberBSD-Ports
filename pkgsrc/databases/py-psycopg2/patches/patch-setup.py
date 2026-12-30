$NetBSD$

Use the target buildlink tree without executing a foreign pg_config.

--- setup.py.orig
+++ setup.py
@@ -77,6 +77,9 @@
 class PostgresConfig:
     def __init__(self, build_ext):
         self.build_ext = build_ext
+        self.target_prefix = os.environ.get('PSYCOPG2_TARGET_PREFIX')
+        if self.target_prefix:
+            return
         self.pg_config_exe = self.build_ext.pg_config
         if not self.pg_config_exe:
             self.pg_config_exe = self.autodetect_pg_config_path()
@@ -104,6 +107,13 @@
     def query(self, attr_name, *, empty_ok=False):
         """Spawn the pg_config executable, querying for the given config
         name, and return the printed value, sanitized. """
+        if self.target_prefix:
+            if attr_name in ('ldflags', 'cppflags') and empty_ok:
+                return ''
+            path = {'libdir': 'lib', 'includedir': 'include',
+                    'includedir-server': 'include/postgresql/server'}[attr_name]
+            return os.path.join(self.target_prefix, path)
+
         try:
             pg_config_process = subprocess.run(
                 [self.pg_config_exe, "--" + attr_name],
