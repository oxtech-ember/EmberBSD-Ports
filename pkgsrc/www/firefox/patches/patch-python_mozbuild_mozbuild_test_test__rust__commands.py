$NetBSD$

Check that cc-rs receives target flags only for the cross compiler.

--- python/mozbuild/mozbuild/test/test_rust_commands.py.orig
+++ python/mozbuild/mozbuild/test/test_rust_commands.py
@@ -819,6 +819,29 @@
                 env["MOZ_CARGO_WRAP_HOST_LDFLAGS"], '-fuse-ld=lld "-LIBPATH:C:/lib"'
             )
 
+    def test_cross_compile_flags_stay_on_target(self):
+        substs = {
+            "MOZ_CARGO_HOST_CC_ENV_SUFFIX": "h",
+            "MOZ_CARGO_CC_ENV_SUFFIX": "t",
+            "MOZ_CARGO_HOST_CFLAGS_BASE": ["-host"],
+            "MOZ_CARGO_HOST_CXXFLAGS_BASE": ["-hostxx"],
+            "MOZ_CARGO_CFLAGS_BASE": ["-target"],
+            "MOZ_CARGO_CXXFLAGS_BASE": ["-targetxx"],
+        }
+        inherited = {"CFLAGS": "-msse2", "CXXFLAGS": "-msse3"}
+        env = _env(_cmd(), substs, inherited)
+        self.assertNotIn("CFLAGS", env)
+        self.assertNotIn("CXXFLAGS", env)
+        self.assertEqual(env["CFLAGS_h"], "-host")
+        self.assertEqual(env["CXXFLAGS_h"], "-hostxx")
+        self.assertEqual(env["CFLAGS_t"], "-msse2 -target")
+        self.assertEqual(env["CXXFLAGS_t"], "-msse3 -targetxx")
+
+        substs["MOZ_CARGO_HOST_CC_ENV_SUFFIX"] = "t"
+        native = _env(_cmd(), substs, inherited)
+        self.assertEqual(native["CFLAGS"], "-msse2")
+        self.assertEqual(native["CXXFLAGS"], "-msse3")
+
     def test_cflags_assemble_base_lto_computed_pgo(self):
         substs = {
             "MOZ_CARGO_CC_ENV_SUFFIX": "t",
