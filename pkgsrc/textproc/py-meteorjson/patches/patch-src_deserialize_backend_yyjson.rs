# Origin: EmberBSD contributors (AI-assisted).

Use the public yyjson_read_opts ABI with flags zero. Match strings by
type. Keep the subtype for numbers and booleans.

--- src/deserialize/backend/yyjson.rs.orig
+++ src/deserialize/backend/yyjson.rs
@@ -26,6 +26,7 @@
 const TAG_NULL: u8 = 0b00000010;
 const TAG_OBJECT: u8 = 0b00000111;
 const TAG_STRING: u8 = 0b00000101;
+const YYJSON_TYPE_MASK: u8 = 0b00000111;
 const TAG_TRUE: u8 = 0b00001011;
 const TAG_UINT64: u8 = 0b00000100;
 
@@ -91,6 +92,7 @@
         yyjson_read_opts(
             data.as_ptr().cast::<c_char>().cast_mut(),
             data.len(),
+            0,
             &raw const alloc,
             &raw mut err,
         )
@@ -126,7 +128,8 @@
 impl ElementType {
     fn from_tag(elem: *mut yyjson_val) -> Self {
         match unsafe { (*elem).tag as u8 } {
-            TAG_STRING => Self::String,
+            // yyjson also marks strings that need no escaping with YYJSON_SUBTYPE_NOESC.
+            tag if tag & YYJSON_TYPE_MASK == TAG_STRING => Self::String,
             TAG_UINT64 => Self::Uint64,
             TAG_INT64 => Self::Int64,
             TAG_DOUBLE => Self::Double,
@@ -135,7 +138,7 @@
             TAG_FALSE => Self::False,
             TAG_ARRAY => Self::Array,
             TAG_OBJECT => Self::Object,
-            _ => unreachable_unchecked!(),
+            _ => unreachable!("unexpected yyjson tag"),
         }
     }
 }
