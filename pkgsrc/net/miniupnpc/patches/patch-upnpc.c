$NetBSD$

Pass unsigned characters to ctype functions.

--- src/upnpc.c.orig
+++ src/upnpc.c
@@ -53,7 +53,7 @@
 		return 0;
 	while(*s) {
 		/* #define isdigit(c) ((c) >= '0' && (c) <= '9') */
-		if(!isdigit(*s))
+		if(!isdigit((unsigned char)*s))
 			return 0;
 		s++;
 	}
