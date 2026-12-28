# Origin: EmberBSD contributors (AI-assisted).

Use the BSD IPv4 membership request structure on non-Linux systems.

--- examples/platforms/simulation/simul_utils.c.orig
+++ examples/platforms/simulation/simul_utils.c
@@ -107,5 +107,9 @@ InitRxSocket(utilsSocket           *aSocket,
 
     if (aIp4Address)
     {
+#if defined(__linux__)
         struct ip_mreqn     mreq;
+#else
+        struct ip_mreq      mreq;
+#endif
         struct sockaddr_in *sockaddr = &aSocket->mGroupAddr.mSockAddr4;
@@ -121,6 +125,10 @@ InitRxSocket(utilsSocket           *aSocket,
 
         memset(&mreq, 0, sizeof(mreq));
         mreq.imr_multiaddr = sockaddr->sin_addr;
+#if defined(__linux__)
         mreq.imr_address   = *aIp4Address; // This address is used to identify the network interface
+#else
+        mreq.imr_interface = *aIp4Address;
+#endif
 
         rval = setsockopt(fd, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mreq, sizeof(mreq));
