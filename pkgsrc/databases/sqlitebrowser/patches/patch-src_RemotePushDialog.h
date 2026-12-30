$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RemotePushDialog.h.orig
+++ src/RemotePushDialog.h
@@ -3,7 +3,7 @@
 
 #include <QDialog>
 
-class QRegExpValidator;
+class QRegularExpressionValidator;
 
 namespace Ui {
 class RemotePushDialog;
@@ -34,8 +34,8 @@
     QString m_clientCert;
 
     // Validators
-    QRegExpValidator* m_nameValidator;
-    QRegExpValidator* m_branchValidator;
+    QRegularExpressionValidator* m_nameValidator;
+    QRegularExpressionValidator* m_branchValidator;
 
 protected slots:
     void checkInput();
