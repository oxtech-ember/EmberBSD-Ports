$NetBSD$

Cast char values to unsigned char before BSD ctype macros.
Origin: EmberBSD contributors (AI-assisted).

--- common/getopt.c.orig
+++ common/getopt.c
@@ -257,7 +257,7 @@
 
                 if (goo==NULL) {
                     // is the argument a numerical literal that happens to be negative?
-                    if (pos==1 && isdigit(tok[pos])) {
+                    if (pos==1 && isdigit((unsigned char) tok[pos])) {
                         zarray_add(gopt->extraargs, &tok);
                         tok = NULL;
                         break;
