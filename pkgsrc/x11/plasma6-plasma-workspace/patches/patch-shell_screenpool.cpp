$NetBSD$

Include outputs already present at startup when there is no order event.

--- shell/screenpool.cpp.orig
+++ shell/screenpool.cpp
@@ -31,6 +31,7 @@
     connect(qGuiApp, &QGuiApplication::screenRemoved, this, &ScreenPool::handleScreenRemoved);
     connect(qGuiApp, &QGuiApplication::screenAdded, this, &ScreenPool::handleUpdate);
     connect(m_outputOrderWatcher, &OutputOrderWatcher::outputOrderChanged, this, &ScreenPool::handleUpdate);
+    handleUpdate();
 }
 
 ScreenPool::~ScreenPool() = default;
