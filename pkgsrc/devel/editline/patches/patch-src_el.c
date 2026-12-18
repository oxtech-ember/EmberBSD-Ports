$NetBSD$

Keep the secure_getenv fallback private to its only translation unit.
The base library must not export a libc compatibility symbol.
Origin: upstream src/el.c 1.104; local EmberBSD Ports adaptation.
Prepared with AI assistance. Not submitted upstream.
Regression: tests/private-symbols.py, with the compiled library or el.o.

Add EL_MATCH_HIDDEN_FILES and FN_MATCH_HIDDEN_FILES for NetBSD-current sh(1)
dotglob completion. Origin: NetBSD/src bf8158378446 and 0e5b7997a038
(christos@, 2026-08-15). The library ABI and exported symbols do not change.

--- src/el.c.orig
+++ src/el.c
@@ -76,7 +76,8 @@
 #endif
 
 #ifndef HAVE_SECURE_GETENV
-char *secure_getenv(char const *name)
+static char *
+secure_getenv(char const *name)
 {
 	if (issetugid())
 		return 0;
@@ -424,6 +425,13 @@
 		el->el_getenv = va_arg(ap, func_t);
 		break;
 
+	case EL_MATCH_HIDDEN_FILES:
+		if (va_arg(ap, int))
+			el->el_flags |= MATCH_HIDDEN_FILES;
+		else
+			el->el_flags &= ~MATCH_HIDDEN_FILES;
+		break;
+
 	default:
 		rv = -1;
 		break;
@@ -548,6 +556,11 @@
 		rv = 0;
 		break;
 
+	case EL_MATCH_HIDDEN_FILES:
+		*va_arg(ap, int *) = el->el_flags & MATCH_HIDDEN_FILES ? 1 : 0;
+		rv = 0;
+		break;
+
 	default:
 		rv = -1;
 		break;
