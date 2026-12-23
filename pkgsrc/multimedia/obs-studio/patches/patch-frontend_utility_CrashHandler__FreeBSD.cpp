$NetBSD$

Share the BSD crash handler without changing the platform name.

--- frontend/utility/CrashHandler_FreeBSD.cpp.orig
+++ frontend/utility/CrashHandler_FreeBSD.cpp
@@ -22,5 +22,9 @@
 PlatformType CrashHandler::getPlatformType() const
 {
+#ifdef __NetBSD__
+	return PlatformType::NetBSD;
+#else
 	return PlatformType::FreeBSD;
+#endif
 }

