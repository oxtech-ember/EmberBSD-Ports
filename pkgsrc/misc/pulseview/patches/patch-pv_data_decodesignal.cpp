$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/data/decodesignal.cpp.orig
+++ pv/data/decodesignal.cpp
@@ -22,6 +22,7 @@
 #include <limits>
 
 #include <QDebug>
+#include <QRegularExpression>
 
 #include "logic.hpp"
 #include "logicsegment.hpp"
@@ -288,7 +289,7 @@
 			continue;
 
 		QString ch_name = ch.name.toLower();
-		ch_name = ch_name.replace(QRegExp("[-_.]"), " ");
+		ch_name = ch_name.replace(QRegularExpression("[-_.]"), " ");
 
 		shared_ptr<data::SignalBase> match;
 		for (const shared_ptr<data::SignalBase>& s : session_.signalbases()) {
@@ -296,7 +297,7 @@
 				continue;
 
 			QString s_name = s->name().toLower();
-			s_name = s_name.replace(QRegExp("[-_.]"), " ");
+			s_name = s_name.replace(QRegularExpression("[-_.]"), " ");
 
 			if (s->logic_data() &&
 				((ch_name.contains(s_name)) || (s_name.contains(ch_name)))) {
@@ -653,7 +654,7 @@
 	for (const shared_ptr<Decoder>& decoder : stack_) {
 		settings.beginGroup("decoder" + QString::number(decoder_idx++));
 
-		settings.setValue("id", decoder->get_srd_decoder()->id);
+		settings.setValue("id", QString::fromLatin1(decoder->get_srd_decoder()->id));
 		settings.setValue("visible", decoder->visible());
 
 		// Save decoder options
