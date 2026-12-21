$NetBSD$

libc++ std::ranges::find does not accept a pointer to the overloaded
unique_ptr::operator* as a projection. Use a lambda.

--- src/3rdparty/chromium/content/browser/cookie_store/cookie_store_manager.cc.orig	2026-03-16 11:40:07.000000000 +0000
+++ src/3rdparty/chromium/content/browser/cookie_store/cookie_store_manager.cc
@@ -233,7 +233,8 @@
 
     auto existing_subscription_it = std::ranges::find(
         subscriptions, *new_subscription,
-        &std::unique_ptr<CookieChangeSubscription>::operator*);
+        [](const std::unique_ptr<CookieChangeSubscription>& p)
+            -> const CookieChangeSubscription& { return *p; });
     if (existing_subscription_it == subscriptions.end())
       subscriptions.push_back(std::move(new_subscription));
   }
@@ -331,7 +332,8 @@
   for (auto& subscription : all_subscriptions) {
     auto target_subscription_it = std::ranges::find(
         target_subscriptions, *subscription,
-        &std::unique_ptr<CookieChangeSubscription>::operator*);
+        [](const std::unique_ptr<CookieChangeSubscription>& p)
+            -> const CookieChangeSubscription& { return *p; });
     if (target_subscription_it == target_subscriptions.end()) {
       // The subscription is not marked for deletion.
       live_subscriptions.push_back(std::move(subscription));
