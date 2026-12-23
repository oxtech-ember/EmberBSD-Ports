$NetBSD$

Keep the Qt 6 sound effect alive for the lifetime of the window.
Origin: EmberBSD (AI-assisted).

--- src/MainWindow.h.orig
+++ src/MainWindow.h
@@ -16,17 +16,18 @@
 #include <vector>
 #include <QMutex>
 #include <QElapsedTimer>
-#include <QTime>
 #include <QIODevice>
 #include "input/InputDriver.h"
 #include "editor.h"
 #include "tabmanager.h"
 #include <memory>

+class QSoundEffect;
 class MouseSelector;

 class MainWindow : public QMainWindow, public Ui::MainWindow, public InputEventHandler
 {
+	QSoundEffect *completionSound = nullptr;
 	Q_OBJECT

 public:
@@ -41,7 +42,7 @@

 	QTimer *autoReloadTimer;
 	QTimer *waitAfterReloadTimer;
-	QTime renderingTime;
+	QElapsedTimer renderingTime;
 	EditorInterface *customizerEditor;

 	ContextHandle<BuiltinContext> top_ctx;
