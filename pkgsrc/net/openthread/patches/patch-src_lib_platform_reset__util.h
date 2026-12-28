# Origin: EmberBSD contributors (AI-assisted).

Enable the existing reset jump setup on NetBSD POSIX platforms.

--- src/lib/platform/reset_util.h.orig
+++ src/lib/platform/reset_util.h
@@ -47,11 +47,11 @@
                              (!defined(__APPLE__) && (__clang_major__ >= 12))) */
 #else
 #define flush_gcov()
 #endif // defined(OPENTHREAD_ENABLE_COVERAGE) && OPENTHREAD_ENABLE_COVERAGE && defined(__GNUC__)
 
-#if defined(__linux__) || defined(__APPLE__)
+#if defined(__linux__) || defined(__APPLE__) || defined(__NetBSD__)
 #include <setjmp.h>
 #include <unistd.h>
 jmp_buf gResetJump;
 
 #define OT_SETUP_RESET_JUMP(kArgv) \
@@ -62,8 +62,8 @@
         execvp(kArgv[0], kArgv);   \
     }
 
 #else
 #define OT_SETUP_RESET_JUMP(ARGV)
-#endif // defined(__linux__) || defined(__APPLE__)
+#endif // defined(__linux__) || defined(__APPLE__) || defined(__NetBSD__)
 
 #endif // OT_LIB_PLATFORM_RESET_UTIL_H_
