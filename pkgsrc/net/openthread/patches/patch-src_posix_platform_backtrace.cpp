$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/posix/platform/backtrace.cpp.orig
+++ src/posix/platform/backtrace.cpp
@@ -48,7 +48,11 @@
 #if OPENTHREAD_POSIX_CONFIG_BACKTRACE_ENABLE
 static otSysCrashCallback sCrashCallback = nullptr;
 
-void otSysRegisterCrashCallback(otSysCrashCallback aCallback) { sCrashCallback = aCallback; }
+void otSysRegisterCrashCallback(otSysCrashCallback aCallback)
+{
+    sCrashCallback = aCallback;
+    OT_UNUSED_VARIABLE(sCrashCallback);
+}
 #if OPENTHREAD_POSIX_CONFIG_ANDROID_ENABLE || defined(__GLIBC__) || defined(__APPLE__)
 #if OPENTHREAD_POSIX_CONFIG_ANDROID_ENABLE
 #include <log/log.h>
