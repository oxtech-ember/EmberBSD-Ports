$NetBSD$

Use explicit locale conversion on NetBSD. It does not have uselocale().
Keep the current locale if no UTF-8 locale is installed.
Origin: EmberBSD (AI-assisted).

--- intern/cycles/util/string.cpp.orig
+++ intern/cycles/util/string.cpp
@@ -267,15 +267,25 @@
 #else
   locale_t new_locale = utf8_locale_new();
+#  ifdef __NetBSD__
+  const auto convert = [new_locale](wchar_t *out, const char **in, size_t size, mbstate_t *state) {
+    return new_locale ? mbsrtowcs_l(out, in, size, state, new_locale) :
+                        mbsrtowcs(out, in, size, state);
+  };
+#  else
   locale_t old_locale = new_locale ? uselocale(new_locale) : (locale_t) nullptr;
+  const auto convert = mbsrtowcs;
+#  endif
   mbstate_t state = {};
   const char *str_p = str.c_str();
-  const size_t length_wc = mbsrtowcs(nullptr, &str_p, 0, &state);
+  const size_t length_wc = convert(nullptr, &str_p, 0, &state);
   wstring str_wc;
   if (length_wc != (size_t)-1) {
     str_wc.resize(length_wc, 0);
-    mbsrtowcs(str_wc.data(), &str_p, str_wc.size(), &state);
+    convert(str_wc.data(), &str_p, str_wc.size(), &state);
   }
   if (new_locale) {
+#  ifndef __NetBSD__
     uselocale(old_locale);
+#  endif
     freelocale(new_locale);
   }
@@ -294,15 +304,25 @@
 #else
   locale_t new_locale = utf8_locale_new();
+#  ifdef __NetBSD__
+  const auto convert = [new_locale](char *out, const wchar_t **in, size_t size, mbstate_t *state) {
+    return new_locale ? wcsrtombs_l(out, in, size, state, new_locale) :
+                        wcsrtombs(out, in, size, state);
+  };
+#  else
   locale_t old_locale = new_locale ? uselocale(new_locale) : (locale_t) nullptr;
+  const auto convert = wcsrtombs;
+#  endif
   const wchar_t *str_p = str.c_str();
   mbstate_t state = {};
-  const size_t length_mb = wcsrtombs(nullptr, &str_p, 0, &state);
+  const size_t length_mb = convert(nullptr, &str_p, 0, &state);
   string str_mb;
   if (length_mb != (size_t)-1) {
     str_mb.resize(length_mb, 0);
-    wcsrtombs(str_mb.data(), &str_p, str_mb.size(), &state);
+    convert(str_mb.data(), &str_p, str_mb.size(), &state);
   }
   if (new_locale) {
+#  ifndef __NetBSD__
     uselocale(old_locale);
+#  endif
     freelocale(new_locale);
   }
