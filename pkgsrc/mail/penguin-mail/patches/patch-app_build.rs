# Origin: EmberBSD local portability patch (AI-assisted).
--- a/app/build.rs
+++ b/app/build.rs
@@ -3,7 +3,11 @@
 
 fn main() {
     let out = std::env::var("OUT_DIR").expect("cargo sets OUT_DIR");
-    let status = Command::new("glib-compile-resources")
+    // Cross builds must use the build host's GLib resource compiler.
+    println!("cargo:rerun-if-env-changed=GLIB_COMPILE_RESOURCES");
+    let resource_compiler = std::env::var_os("GLIB_COMPILE_RESOURCES")
+        .unwrap_or_else(|| "glib-compile-resources".into());
+    let status = Command::new(resource_compiler)
         .args([
             "--sourcedir",
             "data",
@@ -12,7 +16,7 @@
             "data/penguin-mail.gresource.xml",
         ])
         .status()
-        .expect("glib-compile-resources runs; install libglib2.0-dev-bin");
+        .expect("glib-compile-resources runs; set GLIB_COMPILE_RESOURCES to the host tool");
     assert!(status.success(), "glib-compile-resources failed");
     println!("cargo:rerun-if-changed=data");
     write_language_names(&out);
