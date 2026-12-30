$NetBSD$

Use the native NetBSD interfaces for Android host tools.

--- vendor/adb/sysdeps.h.orig
+++ vendor/adb/sysdeps.h
@@ -679,6 +679,8 @@
 static inline int adb_thread_setname(const std::string& name) {
 #ifdef __APPLE__
     return pthread_setname_np(name.c_str());
+#elif defined(__NetBSD__)
+    return pthread_setname_np(pthread_self(), "%s", const_cast<char*>(name.c_str()));
 #else
     // Both bionic and glibc's pthread_setname_np fails rather than truncating long strings.
     // glibc doesn't have strlcpy, so we have to fake it.
