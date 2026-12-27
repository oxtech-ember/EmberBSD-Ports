$NetBSD$

Cast char values to unsigned char before BSD ctype macros.
Origin: EmberBSD contributors (AI-assisted).

--- common/string_util.c.orig
+++ common/string_util.c
@@ -234,7 +234,7 @@
 
     char *ptr = str;
     char *end = str + strlen(str);
-    for(; ptr != end && isspace(*ptr); ptr++);
+    for(; ptr != end && isspace((unsigned char) *ptr); ptr++);
     // shift the string to the left so the original pointer still works
     memmove(str, ptr, strlen(ptr)+1);
     return str;
@@ -245,7 +245,7 @@
     assert(str != NULL);
 
     char *ptr = str + strlen(str) - 1;
-    for(; ptr+1 != str && isspace(*ptr); ptr--);
+    for(; ptr+1 != str && isspace((unsigned char) *ptr); ptr--);
     *(ptr+1) = '\0';
     return str;
 }
