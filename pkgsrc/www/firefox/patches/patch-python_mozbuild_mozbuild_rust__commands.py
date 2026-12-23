$NetBSD$

Keep target flags out of native Cargo build dependencies.
For example, the Darwin arm64 compiler rejects -msse2 for amd64.

--- python/mozbuild/mozbuild/rust_commands.py.orig
+++ python/mozbuild/mozbuild/rust_commands.py
@@ -551,6 +551,14 @@
         _compiler_flags(substs, cmd.computed_cxxflags, cxx=True)
     )
 
+    # cc-rs also reads global flags when it builds host tools.
+    # Keep the pkgsrc flags on the target compiler only.
+    if host_suffix != target_suffix:
+        for name in ("CFLAGS", "CXXFLAGS"):
+            if flags := env.pop(name, None):
+                key = f"{name}_{target_suffix}"
+                env[key] = f"{flags} {env[key]}".strip()
+
     if incremental := substs.get("CARGO_INCREMENTAL"):
         env["CARGO_INCREMENTAL"] = incremental
 
