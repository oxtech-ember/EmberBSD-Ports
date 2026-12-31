$NetBSD$

Use explicit Qt 6 types, widget headers and contiguous storage.

--- src/window.cpp.orig
+++ src/window.cpp
@@ -1,2 +1,11 @@
+#include <QApplication>
+#include <QClipboard>
+#include <QDesktopServices>
+#include <QDragEnterEvent>
+#include <QDropEvent>
+#include <QFileDialog>
+#include <QMessageBox>
+#include <QMimeData>
+#include <QSettings>
 #include <QMenuBar>
 
@@ -79,5 +88,5 @@
     QObject::connect(open_external_action, &QAction::triggered, this, &Window::on_open_external);
     this->addAction(open_external_action);
-    open_external_action->setShortcut(QKeySequence(Qt::ALT + Qt::Key_S));
+    open_external_action->setShortcut(QKeySequence(Qt::ALT | Qt::Key_S));
 
     QList<QKeySequence> quitShortcuts = {QKeySequence::Quit, QKeySequence::Close};
@@ -181,5 +190,5 @@
 
     view_menu->addAction(hide_menuBar_action);
-    hide_menuBar_action->setShortcut(Qt::CTRL + Qt::SHIFT + Qt::Key_C);
+    hide_menuBar_action->setShortcut(QKeySequence(Qt::CTRL | Qt::SHIFT | Qt::Key_C));
     hide_menuBar_action->setCheckable(true);
     QObject::connect(hide_menuBar_action, &QAction::toggled, this, &Window::on_hide_menuBar);
