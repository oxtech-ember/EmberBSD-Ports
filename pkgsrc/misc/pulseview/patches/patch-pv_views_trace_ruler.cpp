$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/views/trace/ruler.cpp.orig
+++ pv/views/trace/ruler.cpp
@@ -175,7 +175,7 @@
 		tr("Disable mouse hover marker") : tr("Enable mouse hover marker"));
 
 	event->setAccepted(true);
-	menu->popup(event->globalPos());
+	menu->popup(event->globalPosition().toPoint());
 }
 
 void Ruler::resizeEvent(QResizeEvent*)
@@ -283,7 +283,7 @@
 		const int rightedge = width();
 		const int x_tick = tick.first;
 		if ((x_tick > leftedge) && (x_tick < rightedge)) {
-			const int x_left_bound = QFontMetrics(font()).width(tick.second) / 2;
+			const int x_left_bound = QFontMetrics(font()).horizontalAdvance(tick.second) / 2;
 			const int x_right_bound = rightedge - x_left_bound;
 			const int x_legend = min(max(x_tick, x_left_bound), x_right_bound);
 			p.drawText(x_legend, ValueMargin, 0, text_height,
