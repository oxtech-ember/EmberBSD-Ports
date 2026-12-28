# Origin: EmberBSD contributors (AI-assisted).

Link the bounded reader from the shared yyjson package.

--- build.rs.orig
+++ build.rs
@@ -36,7 +36,6 @@
     }
 
     println!("cargo:rerun-if-changed=build.rs");
-    println!("cargo:rerun-if-changed=include/yyjson/*");
     println!("cargo:rerun-if-env-changed=CC");
     println!("cargo:rerun-if-env-changed=CFLAGS");
     println!("cargo:rerun-if-env-changed=LDFLAGS");
@@ -61,16 +60,9 @@
         println!("cargo:rustc-cfg=feature=\"avx512\"");
     }
 
-    cc::Build::new()
-        .file("include/yyjson/yyjson.c")
-        .include("include/yyjson")
-        .define("YYJSON_DISABLE_INCR_READER", "1")
-        .define("YYJSON_DISABLE_NON_STANDARD", "1")
-        .define("YYJSON_DISABLE_UTF8_VALIDATION", "1")
-        .define("YYJSON_DISABLE_UTILS", "1")
-        .define("YYJSON_DISABLE_WRITER", "1")
-        .define("YYJSON_READER_DEPTH_LIMIT", "1024")
-        .compile("yyjson")
+    let libdir = std::env::var("YYJSON_LIB_DIR").expect("YYJSON_LIB_DIR");
+    println!("cargo:rustc-link-search=native={libdir}");
+    println!("cargo:rustc-link-lib=static=yyjson-reader");
 }
 
 fn not_supported(flavor: &str) {
