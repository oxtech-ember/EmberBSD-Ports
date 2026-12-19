$NetBSD: patch-third__party_angle_src_common_system__utils__linux.cpp,v 1.1 2026/08/24 12:51:47 ryoon Exp $

Origin: NetBSD pkgsrc. EmberBSD adapted the patch to Firefox 162 (AI-assisted).

--- third_party/angle/src/common/system_utils_linux.cpp.orig
+++ third_party/angle/src/common/system_utils_linux.cpp
@@ -78,6 +78,8 @@
     ASSERT(strlen(name) < 16);
 #if defined(__DragonFly__) || defined(__FreeBSD__) || defined(__OpenBSD__)
     pthread_set_name_np(pthread_self(), name);
+#elif defined(__NetBSD__)
+    pthread_setname_np(pthread_self(), "%s", (void *)name);
 #else
     pthread_setname_np(pthread_self(), name);
 #endif
