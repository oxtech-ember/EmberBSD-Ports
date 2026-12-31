$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/widgets/flowlayout.cpp.orig
+++ pv/widgets/flowlayout.cpp
@@ -146,7 +146,8 @@
 			size.setHeight(h);
 	}
 
-	size += QSize(2 * margin(), 2 * margin());
+	const QMargins margins = contentsMargins();
+	size += QSize(margins.left() + margins.right(), margins.top() + margins.bottom());
 
 	return size;
 }
