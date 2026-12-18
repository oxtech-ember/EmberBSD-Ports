$NetBSD$

Add EL_MATCH_HIDDEN_FILES and FN_MATCH_HIDDEN_FILES for NetBSD-current sh(1)
dotglob completion. Origin: NetBSD/src bf8158378446 and 0e5b7997a038
(christos@, 2026-08-15). The library ABI and exported symbols do not change.

--- src/el.h.orig
+++ src/el.h
@@ -59,6 +59,7 @@
 #define	NO_RESET	0x080
 #define	FIXIO		0x100
 #define	FROM_ELLINE	0x200
+#define	MATCH_HIDDEN_FILES	0x400
 
 typedef unsigned char el_action_t;	/* Index to command array	*/
 
