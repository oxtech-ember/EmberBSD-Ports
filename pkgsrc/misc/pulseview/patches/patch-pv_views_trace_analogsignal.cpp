$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/views/trace/analogsignal.cpp.orig
+++ pv/views/trace/analogsignal.cpp
@@ -1268,13 +1268,14 @@
 		// https://txt2re.com/index-c++.php3?s=0.1V&1&-13
 		QString re1 = "([+-]?\\d*[\\.,]?\\d*)"; // Float value
 		QString re2 = "([a-zA-Z]*)"; // SI unit
-		QRegExp regex(re1 + re2);
+		QRegularExpression regex("^(" + re1 + re2 + ")$");
 
 		const QString text = conv_threshold_cb_->currentText();
-		if (!regex.exactMatch(text))
+		const QRegularExpressionMatch match = regex.match(text);
+		if (!match.hasMatch())
 			return;  // String doesn't match the regex
 
-		QStringList tokens = regex.capturedTexts();
+		QStringList tokens = match.capturedTexts();
 
 		// For now, we simply assume that the unit is volt without modifiers
 		const double thr = tokens.at(1).toDouble();
@@ -1295,13 +1296,14 @@
 		QString re3 = "\\/"; // Forward slash, not captured
 		QString re4 = "([+-]?\\d*[\\.,]?\\d*)"; // Float value
 		QString re5 = "([a-zA-Z]*)"; // SI unit
-		QRegExp regex(re1 + re2 + re3 + re4 + re5);
+		QRegularExpression regex("^(" + re1 + re2 + re3 + re4 + re5 + ")$");
 
 		const QString text = conv_threshold_cb_->currentText();
-		if (!regex.exactMatch(text))
+		const QRegularExpressionMatch match = regex.match(text);
+		if (!match.hasMatch())
 			return;  // String doesn't match the regex
 
-		QStringList tokens = regex.capturedTexts();
+		QStringList tokens = match.capturedTexts();
 
 		// For now, we simply assume that the unit is volt without modifiers
 		const double low_thr = tokens.at(1).toDouble();
