$NetBSD$

Detect concurrent desktop instances with a per-user Qt lock on NetBSD.
Origin: EmberBSD (AI-assisted).

--- frontend/utility/platform-x11.cpp.orig
+++ frontend/utility/platform-x11.cpp
@@ -67,4 +67,19 @@
 using std::string;
 using std::vector;
+
+#ifdef __NetBSD__
+#include <QDir>
+#include <QLockFile>
+#include <QStandardPaths>
+
+void CheckIfAlreadyRunning(bool &already_running)
+{
+	const auto runtime = QStandardPaths::writableLocation(QStandardPaths::RuntimeLocation);
+	const QDir directory(runtime.isEmpty() ? QDir::homePath() : runtime);
+	static QLockFile lock(directory.filePath(QStringLiteral(".obs-studio.lock")));
+	lock.setStaleLockTime(0);
+	already_running = !lock.isLocked() && !lock.tryLock(0) && lock.error() == QLockFile::LockFailedError;
+}
+#endif

 #ifdef __linux__
