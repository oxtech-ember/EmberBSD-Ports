$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/views/decoder_binary/QHexView.cpp.orig
+++ pv/views/decoder_binary/QHexView.cpp
@@ -409,7 +409,7 @@
 				painter.setPen(palette().color(QPalette::Text));
 			}
 
-			painter.drawText(x, y, QString(ch));
+			painter.drawText(x, y, QString(1, QChar(ch)));
 			x += charWidth_;
 		}
 
