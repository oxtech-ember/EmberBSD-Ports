# Origin: EmberBSD contributors (AI-assisted).

Reap only the radio started with forkpty. Give the child time to stop.
Set a nonzero PTY speed on NetBSD.

--- src/posix/platform/hdlc_interface.hpp.orig
+++ src/posix/platform/hdlc_interface.hpp
@@ -245,7 +245,7 @@
     void CloseFile(void);
 
 #if OPENTHREAD_POSIX_CONFIG_RCP_PTY_ENABLE
-    static int ForkPty(const Url::Url &aRadioUrl);
+    static int ForkPty(const Url::Url &aRadioUrl, int &aChildPid);
 #endif
     static int OpenUnixSocket(const Url::Url &aRadioUrl);
 
@@ -259,6 +259,7 @@
     RxFrameBuffer       *mReceiveFrameBuffer;
 
     int             mSockFd;
+    int             mForkPtyPid;
     uint32_t        mBusSpeed;
     Hdlc::Decoder   mHdlcDecoder;
     const Url::Url &mRadioUrl;
