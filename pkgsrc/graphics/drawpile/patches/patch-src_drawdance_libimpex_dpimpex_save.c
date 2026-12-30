$NetBSD$

--- src/drawdance/libimpex/dpimpex/save.c.orig
+++ src/drawdance/libimpex/dpimpex/save.c
@@ -1144,7 +1144,7 @@
 #    define PREFERRED_PATH_SEPARATOR "\\"
 #    define POSSIBLE_PATH_SEPARATORS "\\/"
 #elif defined(__EMSCRIPTEN__) || defined(__APPLE__) || defined(__linux__) \
-    || defined(__HAIKU__)
+    || defined(__HAIKU__) || defined(__NetBSD__)
 #    define PREFERRED_PATH_SEPARATOR "/"
 #    define POSSIBLE_PATH_SEPARATORS "/"
 #else
