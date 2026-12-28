# Origin: EmberBSD contributors (AI-assisted).

Use the BSD IPv4 membership request. Keep the default receive buffer
if the requested size exceeds the NetBSD socket limit.

--- examples/platforms/simulation/simul_utils.c.orig
+++ examples/platforms/simulation/simul_utils.c
@@ -103,11 +103,22 @@
     ExpectOrExitWithErrorMsg(rval != -1, "setsockopt(RxFd, SO_REUSEPORT)");
 
     rval = setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &rcvBufSize, sizeof(rcvBufSize));
+#if defined(__NetBSD__)
+    if (rval == -1 && errno == ENOBUFS)
+    {
+        // Keep the system default when the requested buffer exceeds sb_max.
+        rval = 0;
+    }
+#endif
     ExpectOrExitWithErrorMsg(rval != -1, "setsockopt(RxFd, SO_RCVBUF)");
 
     if (aIp4Address)
     {
+#if defined(__linux__)
         struct ip_mreqn     mreq;
+#else
+        struct ip_mreq      mreq;
+#endif
         struct sockaddr_in *sockaddr = &aSocket->mGroupAddr.mSockAddr4;
 
         rval = setsockopt(fd, IPPROTO_IP, IP_MULTICAST_IF, aIp4Address, sizeof(*aIp4Address));
@@ -121,7 +132,11 @@
 
         memset(&mreq, 0, sizeof(mreq));
         mreq.imr_multiaddr = sockaddr->sin_addr;
+#if defined(__linux__)
         mreq.imr_address   = *aIp4Address; // This address is used to identify the network interface
+#else
+        mreq.imr_interface = *aIp4Address;
+#endif
 
         rval = setsockopt(fd, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mreq, sizeof(mreq));
         ExpectOrExitWithErrorMsg(rval != -1, "setsockopt(RxFd, IP_ADD_MEMBERSHIP)");
