$NetBSD$

Add EL_MATCH_HIDDEN_FILES and FN_MATCH_HIDDEN_FILES for NetBSD-current sh(1)
dotglob completion. Origin: NetBSD/src bf8158378446 and 0e5b7997a038
(christos@, 2026-08-15). The library ABI and exported symbols do not change.

--- src/histedit.h.orig
+++ src/histedit.h
@@ -161,6 +161,7 @@
 #define	EL_SAFEREAD	25	/* , int);			      set/get */
 #define	EL_WORDCHARS	26	/* , const Char *);		      set/get */
 #define	EL_GETENV	27	/* , char *(*func)(const char *);     set/get */
+#define	EL_MATCH_HIDDEN_FILES	28	/* , int);		      set/get */
 
 #define	EL_BUILTIN_GETCFN	(NULL)
 
