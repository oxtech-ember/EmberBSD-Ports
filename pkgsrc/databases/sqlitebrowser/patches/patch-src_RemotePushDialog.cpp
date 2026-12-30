$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RemotePushDialog.cpp.orig
+++ src/RemotePushDialog.cpp
@@ -1,8 +1,9 @@
 #include <QPushButton>
 #include <QUrlQuery>
-#include <QRegExpValidator>
+#include <QRegularExpression>
+#include <QRegularExpressionValidator>
 
-#include <json.hpp>
+#include <nlohmann/json.hpp>
 
 #include "RemotePushDialog.h"
 #include "ui_RemotePushDialog.h"
@@ -16,8 +17,8 @@
     ui(new Ui::RemotePushDialog),
     m_host(host),
     m_clientCert(clientCert),
-    m_nameValidator(new QRegExpValidator(QRegExp("^[a-z,A-Z,0-9,\\.,\\-,\\_,\\(,\\),\\+,\\ ]+$"), this)),
-    m_branchValidator(new QRegExpValidator(QRegExp("^[a-z,A-Z,0-9,\\^,\\.,\\-,\\_,\\/,\\(,\\),\\:,\\&,\\ )]+$"), this))
+    m_nameValidator(new QRegularExpressionValidator(QRegularExpression("^[a-z,A-Z,0-9,\\.,\\-,\\_,\\(,\\),\\+,\\ ]+$"), this)),
+    m_branchValidator(new QRegularExpressionValidator(QRegularExpression("^[a-z,A-Z,0-9,\\^,\\.,\\-,\\_,\\/,\\(,\\),\\:,\\&,\\ )]+$"), this))
 {
     // Create UI
     ui->setupUi(this);
