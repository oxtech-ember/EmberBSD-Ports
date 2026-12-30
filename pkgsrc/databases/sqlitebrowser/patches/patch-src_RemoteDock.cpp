$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RemoteDock.cpp.orig
+++ src/RemoteDock.cpp
@@ -1,4 +1,5 @@
 #include <QClipboard>
+#include <QRegularExpression>
 #include <QCryptographicHash>
 #include <QDesktopServices>
 #include <QFileInfo>
@@ -7,7 +8,7 @@
 #include <QUrl>
 #include <QUrlQuery>
 
-#include <json.hpp>
+#include <nlohmann/json.hpp>
 
 #include "RemoteDock.h"
 #include "ui_RemoteDock.h"
@@ -369,7 +370,7 @@
     // The default suggestion for a database name is the local file name. If it is a remote file (like when it initially was fetched using DB4S),
     // the extra bit of information at the end of the name gets removed first.
     QString name = QFileInfo(path).fileName();
-    name = name.remove(QRegExp("_[0-9]+.remotedb$"));
+    name = name.remove(QRegularExpression("_[0-9]+.remotedb$"));
 
     // Show the user a dialog for setting all the commit details
     QString host = RemoteNetwork::get().getInfoFromClientCert(remoteModel->currentClientCertificate(), RemoteNetwork::CertInfoServer);
