# Origin: EmberBSD contributors (AI-assisted).

Set a nonzero speed on the pseudo-terminal. B0 hangs up the RCP on NetBSD.

--- src/posix/platform/hdlc_interface.cpp.orig
+++ src/posix/platform/hdlc_interface.cpp
@@ -730,6 +730,10 @@
         memset(&tios, 0, sizeof(tios));
         cfmakeraw(&tios);
         tios.c_cflag = CS8 | HUPCL | CREAD | CLOCAL;
+#if defined(__NetBSD__)
+        VerifyOrDie(cfsetispeed(&tios, B115200) != -1, OT_EXIT_ERROR_ERRNO);
+        VerifyOrDie(cfsetospeed(&tios, B115200) != -1, OT_EXIT_ERROR_ERRNO);
+#endif
 
         VerifyOrDie((pid = forkpty(&fd, nullptr, &tios, nullptr)) != -1, OT_EXIT_ERROR_ERRNO);
     }
