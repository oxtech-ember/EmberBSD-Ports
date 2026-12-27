$NetBSD$

Use the immutable C locale on NetBSD without changing thread state.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- rcl_yaml_param_parser/src/parse.c.orig
+++ rcl_yaml_param_parser/src/parse.c
@@ -810,7 +810,7 @@
   c_locale = _create_locale(LC_NUMERIC, "C");
   return TRUE;
 }
-#else
+#elif !defined(__NetBSD__)
 static locale_t c_locale = 0;
 static once_flag c_locale_once_flag = ONCE_FLAG_INIT;
 
@@ -841,6 +841,8 @@
   }
 
   return _strtod_l(nptr, endptr, c_locale);
+#elif defined(__NetBSD__)
+  return strtod_l(nptr, endptr, LC_C_LOCALE);
 #else
   call_once(&c_locale_once_flag, init_c_locale);
 
@@ -883,7 +885,7 @@
     (0 == strcmp(value, "-.Inf")) ||
     (0 == strcmp(value, "-.INF")))
   {
-    for (iter_ptr = value; !isalpha(*iter_ptr); ) {
+    for (iter_ptr = value; !isalpha((unsigned char)*iter_ptr); ) {
       iter_ptr += 1;
     }
     dval = strtod_locale_independent(iter_ptr, &endptr);
