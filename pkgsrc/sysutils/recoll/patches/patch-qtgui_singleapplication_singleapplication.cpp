$NetBSD$

Pass the logical name to Qt so it chooses the configured IPC backend.
QNativeIpcKey defaults to POSIX shared memory even on a System V only
Qt build, which makes the GUI exit before opening its first window.

--- qtgui/singleapplication/singleapplication.cpp.orig
+++ qtgui/singleapplication/singleapplication.cpp
@@ -69,18 +69,10 @@
     // By explicitly attaching it and then deleting it we make sure that the
     // memory is deleted even after the process has crashed on Unix.
-#if QT_VERSION >= QT_VERSION_CHECK(6, 6, 0)
-    d->memory = new QSharedMemory( QNativeIpcKey( d->blockServerName ) );
-#else
     d->memory = new QSharedMemory( d->blockServerName );
-#endif
     d->memory->attach();
     delete d->memory;
 #endif
     // Guarantee thread safe behaviour with a shared memory block.
-#if QT_VERSION >= QT_VERSION_CHECK(6, 6, 0)
-    d->memory = new QSharedMemory( QNativeIpcKey( d->blockServerName ) );
-#else
     d->memory = new QSharedMemory( d->blockServerName );
-#endif

     // Create a shared memory block
