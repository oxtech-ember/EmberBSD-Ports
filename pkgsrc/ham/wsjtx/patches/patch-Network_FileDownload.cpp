$NetBSD$

Use the Qt 6 redirect policy API instead of the removed boolean attribute.

--- Network/FileDownload.cpp.orig
+++ Network/FileDownload.cpp
@@ -174,1 +174,1 @@
-  request_.setAttribute(QNetworkRequest::FollowRedirectsAttribute, true);
+  request_.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);

