$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/toolbars/mainbar.cpp.orig
+++ pv/toolbars/mainbar.cpp
@@ -894,7 +894,7 @@
 
 		QString str = tr("Total sampling time: %1").arg(
 			pv::util::format_time_si(sec, pv::util::SIPrefix::unspecified, 0, "s", false));
-		QToolTip::showText(help_event->globalPos(), str);
+		QToolTip::showText(help_event->globalPosition().toPoint(), str);
 
 		return true;
 	}
