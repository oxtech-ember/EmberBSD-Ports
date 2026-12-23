$NetBSD$

The SIGINT, SIGQUIT and SIGTERM handler keeps a pointer to the SlaveBase
object, and the destructor does not clear it. A signal after the destruction
sets the kill flag through the empty private pointer. The worker then gets
SIGSEGV inside the handler.

--- src/core/slavebase.cpp.orig
+++ src/core/slavebase.cpp
@@ -303,6 +303,12 @@
 
 SlaveBase::~SlaveBase()
 {
+#ifdef Q_OS_UNIX
+    // The signal handler reads this pointer. A signal can arrive after this object is gone.
+    if (globalSlave == this) {
+        globalSlave = nullptr;
+    }
+#endif
 #ifdef Q_OS_WIN
     if (d->terminateWatcherStarted) {
         KIOPrivate::stopTerminateWatcher();
