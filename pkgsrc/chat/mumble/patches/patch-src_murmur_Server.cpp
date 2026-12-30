$NetBSD$

Keep profiler-only calls out of builds without Tracy.

--- src/murmur/Server.cpp.orig
+++ src/murmur/Server.cpp
@@ -79,7 +79,9 @@
 
 
 Server::Server(int snum, QObject *p) : QThread(p) {
+#ifdef TRACY_ENABLE
 	tracy::SetThreadName("mumble-server");
+#endif
 
 	bValid     = true;
 	iServerNum = snum;
@@ -762,7 +764,9 @@
 }
 
 void Server::run() {
+#ifdef TRACY_ENABLE
 	tracy::SetThreadName("Audio");
+#endif
 
 	qint32 len;
 #if defined(__LP64__)
