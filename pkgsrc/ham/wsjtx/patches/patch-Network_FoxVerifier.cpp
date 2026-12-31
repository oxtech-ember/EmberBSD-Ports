$NetBSD$

Use the Qt 6 redirect policy API instead of the removed boolean attribute.

--- Network/FoxVerifier.cpp.orig
+++ Network/FoxVerifier.cpp
@@ -28,1 +28,1 @@
-    request_.setAttribute(QNetworkRequest::FollowRedirectsAttribute, true);
+    request_.setAttribute(QNetworkRequest::RedirectPolicyAttribute, QNetworkRequest::NoLessSafeRedirectPolicy);

