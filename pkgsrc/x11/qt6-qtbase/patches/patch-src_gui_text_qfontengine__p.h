$NetBSD$

QTBUG-151629: limit the nesting depth of a COLRv1 paint graph.
Backport of the qtbase 6.12 commit 277022d93a3323e280e18713b718f88034f108b5.

--- src/gui/text/qfontengine_p.h.orig
+++ src/gui/text/qfontengine_p.h
@@ -44,6 +44,11 @@
 
 Q_DECLARE_LOGGING_CATEGORY(lcColrv1)
 
+// Upper bound on the nesting depth of a COLRv1 paint graph.
+#if !defined(QT_MAX_COLRV1_NESTING_DEPTH)
+#  define QT_MAX_COLRV1_NESTING_DEPTH 100
+#endif
+
 class Q_GUI_EXPORT QFontEngine
 {
 public:
@@ -164,6 +169,7 @@
     }
 
     static int maxCachedGlyphSize();
+    static constexpr int maxColrv1NestingDepth() { return QT_MAX_COLRV1_NESTING_DEPTH; }
 
     virtual QFixed emSquareSize() const;
 
