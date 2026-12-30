$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/sqltextedit.cpp.orig
+++ src/sqltextedit.cpp
@@ -28,20 +28,28 @@
     registerImage(SqlUiLexer::ApiCompleterIconIdColumn, QImage(":/icons/field"));
     registerImage(SqlUiLexer::ApiCompleterIconIdSchema, QImage(":/icons/database"));
 
+#if QT_VERSION >= QT_VERSION_CHECK(6, 0, 0)
+#define CAST_KEYS(k) QKeyCombination(k).toCombined()
+#else
+#define CAST_KEYS(k) k
+#endif
+
     // Remove command bindings that would interfere with our shortcutToggleComment
-    QsciCommand * command = standardCommands()->boundTo(Qt::ControlModifier+Qt::Key_Slash);
+    QsciCommand * command = standardCommands()->boundTo(CAST_KEYS(Qt::ControlModifier | Qt::Key_Slash));
     command->setKey(0);
-    command = standardCommands()->boundTo(Qt::ControlModifier+Qt::ShiftModifier+Qt::Key_Slash);
+    command = standardCommands()->boundTo(CAST_KEYS(Qt::ControlModifier | Qt::ShiftModifier | Qt::Key_Slash));
     command->setKey(0);
 
     // Change command binding for Ctrl+T so it doesn't interfere with "Open tab"
-    command = standardCommands()->boundTo(Qt::ControlModifier+Qt::Key_T);
-    command->setKey(Qt::ControlModifier+Qt::ShiftModifier+Qt::Key_Up);
+    command = standardCommands()->boundTo(CAST_KEYS(Qt::ControlModifier | Qt::Key_T));
+    command->setKey(CAST_KEYS(Qt::ControlModifier | Qt::ShiftModifier | Qt::Key_Up));
 
     // Change command binding for Ctrl+Shift+T so it doesn't interfere with "Open SQL file"
-    command = standardCommands()->boundTo(Qt::ControlModifier+Qt::ShiftModifier+Qt::Key_T);
-    command->setKey(Qt::ControlModifier+Qt::ShiftModifier+Qt::Key_Insert);
+    command = standardCommands()->boundTo(CAST_KEYS(Qt::ControlModifier | Qt::ShiftModifier | Qt::Key_T));
+    command->setKey(CAST_KEYS(Qt::ControlModifier | Qt::ShiftModifier | Qt::Key_Insert));
 
+#undef CAST_KEYS
+
     QShortcut* shortcutToggleComment = new QShortcut(QKeySequence(tr("Ctrl+/")), this, nullptr, nullptr, Qt::WidgetShortcut);
     connect(shortcutToggleComment, &QShortcut::activated, this, &SqlTextEdit::toggleBlockComment);
 
