$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RemoteNetwork.cpp.orig
+++ src/RemoteNetwork.cpp
@@ -1,4 +1,5 @@
 #include <QApplication>
+#include <QRegularExpression>
 #include <QtNetwork/QNetworkAccessManager>
 #include <QMessageBox>
 #include <QtNetwork/QNetworkReply>
@@ -12,7 +13,7 @@
 #include <QtNetwork/QNetworkProxyFactory>
 #include <QTimeZone>
 #include <QtNetwork/QNetworkProxy>
-#include <json.hpp>
+#include <nlohmann/json.hpp>
 
 #include <iterator>
 
@@ -168,10 +169,10 @@
             // Get last modified date as provided by the server
             QDateTime last_modified;
             QString content_disposition = reply->rawHeader("Content-Disposition");
-            QRegExp regex("^.*modification-date=\"(.+)\";.*$");
-            regex.setMinimal(true); // Set to non-greedy matching
-            if(regex.indexIn(content_disposition) != -1)
-                last_modified = QDateTime::fromString(regex.cap(1), Qt::ISODate);
+            const static QRegularExpression regex("^.*modification-date=\"(.+)\";.*$", QRegularExpression::InvertedGreedinessOption);
+            const QRegularExpressionMatch match = regex.match(content_disposition);
+            if(match.hasMatch())
+                last_modified = QDateTime::fromString(match.captured(1), Qt::ISODate);
 
             // Extract all other information from reply and send it to slots
             emit fetchFinished(reply->url().fileName(),
@@ -385,7 +386,7 @@
     request.setUrl(url);
     request.setRawHeader("User-Agent", QString("%1 %2").arg(qApp->organizationName(), APP_VERSION).toUtf8());
 #if QT_VERSION >= QT_VERSION_CHECK(5, 6, 0)
-    request.setAttribute(QNetworkRequest::FollowRedirectsAttribute, true);
+    request.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);
 #endif
 
     // Set SSL configuration when trying to access a file via the HTTPS protocol.
