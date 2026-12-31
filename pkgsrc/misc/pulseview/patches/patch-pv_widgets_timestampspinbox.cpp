$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/widgets/timestampspinbox.cpp.orig
+++ pv/widgets/timestampspinbox.cpp
@@ -20,7 +20,7 @@
 #include "timestampspinbox.hpp"
 
 #include <QLineEdit>
-#include <QRegExp>
+#include <QRegularExpression>
 
 namespace pv {
 namespace widgets {
@@ -76,7 +76,7 @@
 {
 	const QFontMetrics fm(fontMetrics());
 	const int l = round(value_).str().size() + precision_ + 10;
-	const int w = fm.width(QString(l, '0'));
+	const int w = fm.horizontalAdvance(QString(l, '0'));
 	const int h = lineEdit()->minimumSizeHint().height();
 	return QSize(w, h);
 }
@@ -93,10 +93,11 @@
 
 void TimestampSpinBox::on_editingFinished()
 {
-	QRegExp re(R"(\s*([-+]?)\s*([0-9]+\.?[0-9]*).*)");
+	QRegularExpression re(R"(^\s*([-+]?)\s*([0-9]+\.?[0-9]*).*$)");
 
-	if (re.exactMatch(text())) {
-		QStringList captures = re.capturedTexts();
+	const QRegularExpressionMatch match = re.match(text());
+	if (match.hasMatch()) {
+		QStringList captures = match.capturedTexts();
 		captures.removeFirst(); // remove entire match
 		QString str = captures.join("");
 		setValue(pv::util::Timestamp(str.toStdString()));
