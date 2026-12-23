$NetBSD$

Use the Qt 6 virtual desktop geometry to restore the main window.
Origin: EmberBSD (AI-assisted).

--- src/mainwin.cc.orig
+++ src/mainwin.cc
@@ -69,7 +69,6 @@
 #include "tabmanager.h"

 #include <QMenu>
-#include <QTime>
 #include <QMenuBar>
 #include <QSplitter>
 #include <QFileDialog>
@@ -77,6 +76,7 @@
 #include <QVBoxLayout>
 #include <QLabel>
 #include <QFileInfo>
+#include <QStringConverter>
 #include <QTextStream>
 #include <QStatusBar>
 #include <QDropEvent>
@@ -90,12 +90,12 @@
 #include <QTemporaryFile>
 #include <QDockWidget>
 #include <QClipboard>
-#include <QDesktopWidget>
+#include <QScreen>
 #include <string>
 #include "QWordSearchField.h"
 #include <QSettings> //Include QSettings for direct operations on settings arrays
 #include "QSettingsCached.h"
-#include <QSound>
+#include <QSoundEffect>

 #define ENABLE_3D_PRINTING
 #include "OctoPrint.h"
@@ -572,8 +572,8 @@
 		// again.
 		// On Windows that causes the main window to open in a not
 		// easily reachable place.
-		auto desktop = QApplication::desktop();
-		auto desktopRect = desktop->frameGeometry().adjusted(250, 150, -250, -150).normalized();
+		auto desktop = QGuiApplication::primaryScreen();
+		auto desktopRect = desktop->virtualGeometry().adjusted(250, 150, -250, -150).normalized();
 		auto windowRect = frameGeometry();
 		if (!desktopRect.intersects(windowRect)) {
 			windowRect.moveCenter(desktopRect.center());
@@ -633,7 +633,7 @@

 void MainWindow::initActionIcon(QAction *action, const char *darkResource, const char *lightResource)
 {
-	int defaultcolor = viewerToolBar->palette().background().color().lightness();
+	int defaultcolor = viewerToolBar->palette().window().color().lightness();
 	const char *resource = (defaultcolor > 165) ? darkResource : lightResource;
 	action->setIcon(QIcon(resource));
 }
@@ -1419,7 +1419,7 @@
 	// see MainWindow::saveBackup()
 	file->resize(0);
 	QTextStream writer(file);
-	writer.setCodec("UTF-8");
+	writer.setEncoding(QStringConverter::Utf8);
 	writer << activeEditor->toPlainText();
 	this->parameterWidget->writeBackupFile(file->fileName());
 	
@@ -2131,7 +2131,11 @@
 	if (Preferences::inst()->getValue("advanced/enableSoundNotification").toBool() && 
 		Preferences::inst()->getValue("advanced/timeThresholdOnRenderCompleteSound").toUInt() <= ms.count()/1000)
 	{
-		QSound::play(":sounds/complete.wav");
+		if (!completionSound) {
+			completionSound = new QSoundEffect(this);
+			completionSound->setSource(QUrl("qrc:/sounds/complete.wav"));
+		}
+		completionSound->play();
 	}

 	renderedEditor = activeEditor;
@@ -2284,7 +2288,7 @@
 	auto e = new QTextEdit(this);
 	e->setAttribute(Qt::WA_DeleteOnClose);
 	e->setWindowFlags(Qt::Window);
-	e->setTabStopWidth(tabStopWidth);
+	e->setTabStopDistance(tabStopWidth);
 	e->setWindowTitle("AST Dump");
 	e->setReadOnly(true);
 	if (root_module) {
@@ -2303,7 +2307,7 @@
 	auto e = new QTextEdit(this);
 	e->setAttribute(Qt::WA_DeleteOnClose);
 	e->setWindowFlags(Qt::Window);
-	e->setTabStopWidth(tabStopWidth);
+	e->setTabStopDistance(tabStopWidth);
 	e->setWindowTitle("CSG Tree Dump");
 	e->setReadOnly(true);
 	if (this->root_node) {
@@ -2323,7 +2327,7 @@
 	auto e = new QTextEdit(this);
 	e->setAttribute(Qt::WA_DeleteOnClose);
 	e->setWindowFlags(Qt::Window);
-	e->setTabStopWidth(tabStopWidth);
+	e->setTabStopDistance(tabStopWidth);
 	e->setWindowTitle("CSG Products Dump");
 	e->setReadOnly(true);
 	e->setPlainText(QString("\nCSG before normalization:\n%1\n\n\nCSG after normalization:\n%2\n\n\nCSG rendering chain:\n%3\n\n\nHighlights CSG rendering chain:\n%4\n\n\nBackground CSG rendering chain:\n%5\n")
