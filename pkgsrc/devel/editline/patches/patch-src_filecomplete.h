$NetBSD$

Add EL_MATCH_HIDDEN_FILES and FN_MATCH_HIDDEN_FILES for NetBSD-current sh(1)
dotglob completion. Origin: NetBSD/src bf8158378446 and 0e5b7997a038
(christos@, 2026-08-15). The library ABI and exported symbols do not change.

--- src/filecomplete.h.orig
+++ src/filecomplete.h
@@ -42,6 +42,7 @@
     const wchar_t *, const wchar_t *, const char *(*)(const char *), size_t,
     int *, int *, int *, int *, unsigned int);
 #define FN_QUOTE_MATCH 1U		/* Quote the returned match */
+#define FN_MATCH_HIDDEN_FILES 2U	/* Match files starting with . */
 
 void fn_display_match_list(EditLine *, char **, size_t, size_t,
 	const char *(*)(const char *));
