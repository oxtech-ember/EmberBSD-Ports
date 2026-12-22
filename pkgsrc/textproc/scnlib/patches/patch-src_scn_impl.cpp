$NetBSD$

Use the scoped flags and bitwise operators of fast_float 9.

--- src/scn/impl.cpp.orig
+++ src/scn/impl.cpp
@@ -721,15 +721,15 @@
 struct fast_float_impl_base : impl_base {
     fast_float::chars_format get_flags() const
     {
-        unsigned format_flags{};
+        fast_float::chars_format format_flags{};
         if ((m_options & float_reader_base::allow_fixed) != 0) {
-            format_flags |= fast_float::fixed;
+            format_flags |= fast_float::chars_format::fixed;
         }
         if ((m_options & float_reader_base::allow_scientific) != 0) {
-            format_flags |= fast_float::scientific;
-        }
-
-        return static_cast<fast_float::chars_format>(format_flags);
+            format_flags |= fast_float::chars_format::scientific;
+        }
+
+        return format_flags;
     }
 };
 
