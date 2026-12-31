$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/views/trace/decodetrace.cpp.orig
+++ pv/views/trace/decodetrace.cpp
@@ -17,9 +17,7 @@
  * along with this program; if not, see <http://www.gnu.org/licenses/>.
  */
 
-extern "C" {
 #include <libsigrokdecode/libsigrokdecode.h>
-}
 
 #include <limits>
 #include <mutex>
@@ -164,7 +162,7 @@
 
 	// Determine shortest string we want to see displayed in full
 	QFontMetrics m(QApplication::font());
-	min_useful_label_width_ = m.width("XX"); // e.g. two hex characters
+	min_useful_label_width_ = m.horizontalAdvance("XX"); // e.g. two hex characters
 
 	default_row_height_ = (ViewItemPaintParams::text_height() * 6) / 4;
 	annotation_height_ = (ViewItemPaintParams::text_height() * 5) / 4;
@@ -1170,7 +1168,7 @@
 
 	QComboBox *selector = new QComboBox(parent);
 
-	selector->addItem("-", qVariantFromValue((void*)nullptr));
+	selector->addItem("-", QVariant::fromValue((void*)nullptr));
 
 	if (!ch->assigned_signal)
 		selector->setCurrentIndex(0);
@@ -1179,7 +1177,7 @@
 		assert(b);
 		if (b->logic_data() && b->enabled()) {
 			selector->addItem(b->name(),
-				qVariantFromValue((void*)b.get()));
+				QVariant::fromValue((void*)b.get()));
 
 			if (ch->assigned_signal == b.get())
 				selector->setCurrentIndex(selector->count() - 1);
@@ -1194,9 +1192,9 @@
 {
 	QComboBox *selector = new QComboBox(parent);
 
-	selector->addItem("0", qVariantFromValue((int)SRD_INITIAL_PIN_LOW));
-	selector->addItem("1", qVariantFromValue((int)SRD_INITIAL_PIN_HIGH));
-	selector->addItem("X", qVariantFromValue((int)SRD_INITIAL_PIN_SAME_AS_SAMPLE0));
+	selector->addItem("0", QVariant::fromValue((int)SRD_INITIAL_PIN_LOW));
+	selector->addItem("1", QVariant::fromValue((int)SRD_INITIAL_PIN_HIGH));
+	selector->addItem("X", QVariant::fromValue((int)SRD_INITIAL_PIN_SAME_AS_SAMPLE0));
 
 	selector->setCurrentIndex(ch->initial_pin_state);
 
@@ -1291,14 +1289,14 @@
 	QPalette selector_palette = owner_->view()->palette();
 
 	if (GlobalSettings::current_theme_is_dark()) {
-		header_palette.setColor(QPalette::Background,
+		header_palette.setColor(QPalette::Window,
 			QColor(255, 255, 255, ExpansionAreaHeaderAlpha));
-		selector_palette.setColor(QPalette::Background,
+		selector_palette.setColor(QPalette::Window,
 			QColor(255, 255, 255, ExpansionAreaAlpha));
 	} else {
-		header_palette.setColor(QPalette::Background,
+		header_palette.setColor(QPalette::Window,
 			QColor(0, 0, 0, ExpansionAreaHeaderAlpha));
-		selector_palette.setColor(QPalette::Background,
+		selector_palette.setColor(QPalette::Window,
 			QColor(0, 0, 0, ExpansionAreaAlpha));
 	}
 
