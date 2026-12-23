$NetBSD$

Use the current Boost.Filesystem regular file query.
Origin: EmberBSD (AI-assisted).

--- src/FileModule.cc.orig
+++ src/FileModule.cc
@@ -66,5 +66,5 @@

 	if (boost::iequals(ext, ".otf") || boost::iequals(ext, ".ttf")) {
-		if (fs::is_regular(path)) {
+		if (fs::is_regular_file(path)) {
 			FontCache::instance()->register_font_file(path);
 		} else {
