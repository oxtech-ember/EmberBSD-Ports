# Origin: EmberBSD contributors (AI-assisted).

Use the public yyjson_read_opts ABI. The old private reader used flags zero.

--- src/deserialize/backend/yyjson.rs.orig
+++ src/deserialize/backend/yyjson.rs
@@ -91,6 +91,7 @@
         yyjson_read_opts(
             data.as_ptr().cast::<c_char>().cast_mut(),
             data.len(),
+            0,
             &raw const alloc,
             &raw mut err,
         )
