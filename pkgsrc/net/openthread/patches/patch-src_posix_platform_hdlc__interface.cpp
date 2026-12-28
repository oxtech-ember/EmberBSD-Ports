# Origin: EmberBSD contributors (AI-assisted).

Reap only the radio started with forkpty. Give the child time to stop.
Set a nonzero PTY speed on NetBSD.

--- src/posix/platform/hdlc_interface.cpp.orig
+++ src/posix/platform/hdlc_interface.cpp
@@ -48,6 +48,7 @@
 #endif
 #endif
 #include <stdarg.h>
+#include <signal.h>
 #include <stdlib.h>
 #include <sys/file.h>
 #include <sys/ioctl.h>
@@ -139,6 +140,7 @@
     , mReceiveFrameContext(nullptr)
     , mReceiveFrameBuffer(nullptr)
     , mSockFd(-1)
+    , mForkPtyPid(-1)
     , mBusSpeed(0)
     , mHdlcDecoder()
     , mRadioUrl(aRadioUrl)
@@ -164,7 +166,7 @@
 #if OPENTHREAD_POSIX_CONFIG_RCP_PTY_ENABLE
     else if (S_ISREG(st.st_mode))
     {
-        mSockFd = ForkPty(mRadioUrl);
+        mSockFd = ForkPty(mRadioUrl, mForkPtyPid);
         VerifyOrExit(mSockFd != -1, error = OT_ERROR_FAILED);
     }
 #endif // OPENTHREAD_POSIX_CONFIG_RCP_PTY_ENABLE
@@ -685,20 +687,62 @@
 
 void HdlcInterface::CloseFile(void)
 {
-    VerifyOrExit(mSockFd != -1);
-
-    VerifyOrExit(0 == close(mSockFd), perror("close RCP"));
-    VerifyOrExit(-1 != wait(nullptr) || errno == ECHILD, perror("wait RCP"));
-
-    mSockFd   = -1;
+    if (mSockFd != -1)
+    {
+        if (close(mSockFd) != 0)
+        {
+            LogWarn("close RCP failed: %s", strerror(errno));
+        }
+
+        mSockFd = -1;
+    }
+
+    // A serial device has no child. Never wait for an unrelated process.
+    if (mForkPtyPid > 0)
+    {
+        constexpr unsigned kGracePeriod = 20;
+        constexpr unsigned kWaitUsec    = 50000;
+
+        for (unsigned attempt = 0; ; attempt++)
+        {
+            pid_t result;
+
+            do
+            {
+                result = waitpid(mForkPtyPid, nullptr, attempt > kGracePeriod ? 0 : WNOHANG);
+            } while (result == -1 && errno == EINTR);
+
+            if (result != 0)
+            {
+                if (result == -1 && errno != ECHILD)
+                {
+                    LogWarn("wait for RCP child failed: %s", strerror(errno));
+                }
+                break;
+            }
+
+            // Only a live child of this process can get here.
+            if (attempt == 0 || attempt == kGracePeriod)
+            {
+                if (kill(mForkPtyPid, attempt == 0 ? SIGTERM : SIGKILL) != 0 && errno != ESRCH)
+                {
+                    LogWarn("stop RCP child failed: %s", strerror(errno));
+                    break;
+                }
+            }
+            if (attempt < kGracePeriod)
+            {
+                usleep(kWaitUsec);
+            }
+        }
+        mForkPtyPid = -1;
+    }
+
     mBusSpeed = 0;
-
-exit:
-    return;
 }
 
 #if OPENTHREAD_POSIX_CONFIG_RCP_PTY_ENABLE
-int HdlcInterface::ForkPty(const Url::Url &aRadioUrl)
+int HdlcInterface::ForkPty(const Url::Url &aRadioUrl, int &aChildPid)
 {
     int           fd            = -1;
     int           pid           = -1;
@@ -730,6 +774,10 @@
         memset(&tios, 0, sizeof(tios));
         cfmakeraw(&tios);
         tios.c_cflag = CS8 | HUPCL | CREAD | CLOCAL;
+#if defined(__NetBSD__)
+        VerifyOrDie(cfsetispeed(&tios, B115200) != -1, OT_EXIT_ERROR_ERRNO);
+        VerifyOrDie(cfsetospeed(&tios, B115200) != -1, OT_EXIT_ERROR_ERRNO);
+#endif
 
         VerifyOrDie((pid = forkpty(&fd, nullptr, &tios, nullptr)) != -1, OT_EXIT_ERROR_ERRNO);
     }
@@ -740,6 +788,7 @@
     }
     else
     {
+        aChildPid = pid;
         VerifyOrDie((rval = fcntl(fd, F_GETFL)) != -1, OT_EXIT_ERROR_ERRNO);
         VerifyOrDie((rval = fcntl(fd, F_SETFL, rval | O_NONBLOCK | O_CLOEXEC)) != -1, OT_EXIT_ERROR_ERRNO);
     }
