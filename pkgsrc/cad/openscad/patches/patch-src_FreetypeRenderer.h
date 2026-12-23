$NetBSD$

Use the cleanup functor without the C++03 base removed in C++17.
Origin: EmberBSD (AI-assisted).

--- src/FreetypeRenderer.h.orig
+++ src/FreetypeRenderer.h
@@ -125,5 +125,5 @@
     };

-    struct done_glyph : public std::unary_function<const GlyphData *, void> {
+    struct done_glyph {
         void operator() (const GlyphData *glyph_data) {
             FT_Done_Glyph(glyph_data->get_glyph());
