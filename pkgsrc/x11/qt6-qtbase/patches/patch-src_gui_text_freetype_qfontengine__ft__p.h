$NetBSD$

QTBUG-151629: limit the nesting depth of a COLRv1 paint graph.
Backport of the qtbase 6.12 commit 277022d93a3323e280e18713b718f88034f108b5.

--- src/gui/text/freetype/qfontengine_ft_p.h.orig
+++ src/gui/text/freetype/qfontengine_ft_p.h
@@ -339,7 +339,8 @@
                        QColor foregroundColor,
                        FT_Color *palette,
                        ushort paletteCount,
-                       QColrPaintGraphRenderer *paintGraphRenderer) const;
+                       QColrPaintGraphRenderer *paintGraphRenderer,
+                       int depth = 0) const;
     mutable glyph_t colrv1_bounds_cache_id = 0;
     mutable QRect colrv1_bounds_cache;
 #endif // QFONTENGINE_FT_SUPPORT_COLRV1
