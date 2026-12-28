# Origin: EmberBSD contributors (AI-assisted).

Use the public yyjson_read_opts ABI. The old private reader used flags zero.

--- src/deserialize/backend/ffi.rs.orig
+++ src/deserialize/backend/ffi.rs
@@ -62,6 +62,7 @@
     pub fn yyjson_read_opts(
         dat: *mut ::core::ffi::c_char,
         len: usize,
+        flags: u32,
         alc: *const yyjson_alc,
         err: *mut yyjson_read_err,
     ) -> *mut yyjson_doc;
