$NetBSD$

Parse protocol numbers in the C locale without changing the thread locale.
NetBSD has explicit locale conversions but does not provide uselocale.

--- spa/include/spa/utils/string.h.orig
+++ spa/include/spa/utils/string.h
@@ -264,6 +264,9 @@
  */
 SPA_API_STRING float spa_strtof(const char *str, char **endptr)
 {
+#ifdef __NetBSD__
+	return strtof_l(str, endptr, LC_C_LOCALE);
+#else
 #ifndef __LOCALE_C_ONLY
 	static locale_t locale = NULL;
 	locale_t prev;
@@ -279,6 +282,7 @@
 	uselocale(prev);
 #endif
 	return v;
+#endif
 }
 
 /**
@@ -314,6 +318,9 @@
  */
 SPA_API_STRING double spa_strtod(const char *str, char **endptr)
 {
+#ifdef __NetBSD__
+	return strtod_l(str, endptr, LC_C_LOCALE);
+#else
 #ifndef __LOCALE_C_ONLY
 	static locale_t locale = NULL;
 	locale_t prev;
@@ -329,6 +336,7 @@
 	uselocale(prev);
 #endif
 	return v;
+#endif
 }
 
 /**
