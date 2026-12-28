# Origin: EmberBSD contributors (AI-assisted).

Enable the existing reset jump setup on NetBSD POSIX platforms.

--- src/lib/platform/reset_util.h.orig
+++ src/lib/platform/reset_util.h
@@ -50,6 +50,6 @@
 #endif // defined(OPENTHREAD_ENABLE_COVERAGE) && OPENTHREAD_ENABLE_COVERAGE && defined(__GNUC__)
 
-#if defined(__linux__) || defined(__APPLE__)
+#if defined(__linux__) || defined(__APPLE__) || defined(__NetBSD__)
 #include <setjmp.h>
 #include <unistd.h>
 jmp_buf gResetJump;
@@ -65,5 +65,5 @@
     }
 
-#endif // defined(__linux__) || defined(__APPLE__)
+#endif // defined(__linux__) || defined(__APPLE__) || defined(__NetBSD__)
 
 #endif // OT_LIB_PLATFORM_RESET_UTIL_H_
