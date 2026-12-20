$NetBSD$

QTBUG-151629: limit the nesting depth of a COLRv1 paint graph.
Backport of the qtbase 6.12 commit 277022d93a3323e280e18713b718f88034f108b5.

--- src/gui/text/freetype/qfontengine_ft.cpp.orig
+++ src/gui/text/freetype/qfontengine_ft.cpp
@@ -1234,10 +1234,17 @@
                                   QColor foregroundColor,
                                   FT_Color *palette,
                                   ushort paletteCount,
-                                  QColrPaintGraphRenderer *paintGraphRenderer) const
+                                  QColrPaintGraphRenderer *paintGraphRenderer,
+                                  int depth) const
 {
     FT_Face face = freetype->face;
 
+    if (maxColrv1NestingDepth() > 0 && depth > maxColrv1NestingDepth()) {
+        qCWarning(lcColrv1) << "COLRv1 graph nested deeper than" << maxColrv1NestingDepth()
+                            << "levels; aborting traversal";
+        return false;
+    }
+
     auto key = std::pair{opaquePaint.p, opaquePaint.insert_root_transform};
     if (loops->contains(key)) {
         qCWarning(lcColrv1) << "Cycle detected in COLRv1 graph";
@@ -1259,7 +1266,7 @@
         FT_OpaquePaint layerPaint;
         layerPaint.p = nullptr;
         while (FT_Get_Paint_Layers(face, &paint.u.colr_layers.layer_iterator, &layerPaint)) {
-            if (!traverseColr1(layerPaint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer))
+            if (!traverseColr1(layerPaint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer, depth + 1))
                 return false;
         }
     } else if (paint.format == FT_COLR_PAINTFORMAT_TRANSFORM
@@ -1331,7 +1338,7 @@
         };
 
         paintGraphRenderer->prependTransform(xform);
-        if (!traverseColr1(nextPaint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer))
+        if (!traverseColr1(nextPaint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer, depth + 1))
             return false;
     } else if (paint.format == FT_COLR_PAINTFORMAT_LINEAR_GRADIENT
                || paint.format == FT_COLR_PAINTFORMAT_RADIAL_GRADIENT
@@ -1456,7 +1463,8 @@
                                foregroundColor,
                                palette,
                                paletteCount,
-                               paintGraphRenderer)) {
+                               paintGraphRenderer,
+                               depth + 1)) {
                 return false;
             }
             if (!traverseColr1(paint.u.composite.source_paint,
@@ -1464,7 +1472,8 @@
                                foregroundColor,
                                palette,
                                paletteCount,
-                               paintGraphRenderer)) {
+                               paintGraphRenderer,
+                               depth + 1)) {
                 return false;
             }
         } else {
@@ -1556,7 +1565,8 @@
                                foregroundColor,
                                palette,
                                paletteCount,
-                               &compositeRenderer)) {
+                               &compositeRenderer,
+                               depth + 1)) {
                 return false;
             }
 
@@ -1566,7 +1576,8 @@
                                foregroundColor,
                                palette,
                                paletteCount,
-                               &compositeRenderer)) {
+                               &compositeRenderer,
+                               depth + 1)) {
                 return false;
             }
             paintGraphRenderer->drawImage(compositeRenderer.endRender());
@@ -1592,7 +1603,7 @@
 
         paintGraphRenderer->appendPath(path);
 
-        if (!traverseColr1(paint.u.glyph.paint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer))
+        if (!traverseColr1(paint.u.glyph.paint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer, depth + 1))
             return false;
     } else if (paint.format == FT_COLR_PAINTFORMAT_COLR_GLYPH) {
         FT_OpaquePaint otherOpaquePaint;
@@ -1607,7 +1618,7 @@
             return false;
         }
 
-        if (!traverseColr1(otherOpaquePaint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer))
+        if (!traverseColr1(otherOpaquePaint, loops, foregroundColor, palette, paletteCount, paintGraphRenderer, depth + 1))
             return false;
     }
 
