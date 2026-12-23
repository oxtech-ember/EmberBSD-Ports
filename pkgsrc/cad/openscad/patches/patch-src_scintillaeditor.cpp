$NetBSD$

Use Qt 6 wheel events and regular expressions.
Origin: EmberBSD (AI-assisted).

--- src/scintillaeditor.cpp.orig
+++ src/scintillaeditor.cpp
@@ -17,4 +17,5 @@
 #include "QSettingsCached.h"

+#include <QRegularExpression>
 #include <QWheelEvent>
 #include<QPoint>
@@ -1027,5 +1028,5 @@
 		if (!wasChanged) qsci->beginUndoAction();

-		if (wheelEvent->delta() < 0)
+		if (wheelEvent->angleDelta().y() < 0)
 		{
 			if (modifyNumber(Qt::Key_Down)) 
@@ -1037,5 +1038,5 @@
 		else
 		{
-			// wheelEvent->delta() > 0
+			// wheelEvent->angleDelta().y() > 0
 			if (modifyNumber(Qt::Key_Up))
 			{
@@ -1057,5 +1058,5 @@
 		if (cmd && (cmd->command() == QsciCommand::Undo || cmd->command() == QsciCommand::Redo))
 			QTimer::singleShot(0, this, SIGNAL(previewRequest()));
-		else if (cmd || wheelEvent->delta())
+		else if (cmd || wheelEvent->angleDelta().y())
 		{
 			// any insert or command (but not undo/redo) cancels the preview after undo
@@ -1072,9 +1073,9 @@
 	auto text=qsci->text(line);
 	auto left=text.left(index);
-	auto dotOnLeft=left.contains(QRegExp("\\.\\d*$"));
+	auto dotOnLeft=left.contains(QRegularExpression("\\.\\d*$"));
 	auto dotJustLeft=index>1 && text[index-2]=='.';
 	auto dotJustRight=text[index]=='.';
-	auto numOnLeft=left.contains(QRegExp("\\d\\.?$")) || left.endsWith("-.");
-	auto numOnRight=text.indexOf(QRegExp("\\.?\\d"),index)==index;
+	auto numOnLeft=left.contains(QRegularExpression("\\d\\.?$")) || left.endsWith("-.");
+	auto numOnRight=text.indexOf(QRegularExpression("\\.?\\d"),index)==index;

 	switch (key)
@@ -1113,14 +1114,14 @@
 	qsci->setCursorPosition(line, index);

-	auto begin=QRegExp("[-+]?\\d*\\.?\\d*$").indexIn(text.left(index));
-
-	QRegExp rx("[_a-zA-Z]");
+	auto begin=QRegularExpression("[-+]?\\d*\\.?\\d*$").match(text.left(index)).capturedStart();
+
+	QRegularExpression rx("^[_a-zA-Z]$");
 	auto check = text.mid(begin-1,1);
-	if(rx.exactMatch(check)) return false;
-
-	auto end=text.indexOf(QRegExp("[^0-9.]"),index);
+	if(rx.match(check).hasMatch()) return false;
+
+	auto end=text.indexOf(QRegularExpression("[^0-9.]"),index);
 	if (end<0) end=text.length();
 	auto nr=text.mid(begin,end-begin);
-	if ( !(nr.contains(QRegExp("^[-+]?\\d*\\.?\\d+$")) && nr.contains(QRegExp("\\d"))) ) return false;
+	if ( !(nr.contains(QRegularExpression("^[-+]?\\d*\\.?\\d+$")) && nr.contains(QRegularExpression("\\d"))) ) return false;
 	auto sign=nr[0]=='+'||nr[0]=='-';
 	if (nr.endsWith('.')) nr=nr.left(nr.length()-1);
@@ -1316,5 +1317,5 @@
 	if (line != -1) {
 		// make sure we don't wrap into new line
-		int len = qsci->text(line).remove(QRegExp("[\n\r]$")).length();
+		int len = qsci->text(line).remove(QRegularExpression("[\n\r]$")).length();
 		int col = std::min(index, len);
 		qsci->setCursorPosition(line, col);
