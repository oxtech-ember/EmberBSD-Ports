$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/posix/platform/udp.cpp.orig
+++ src/posix/platform/udp.cpp
@@ -174,7 +174,8 @@
     return error;
 }
 
-otError receivePacket(int aFd, uint8_t *aPayload, uint16_t &aLength, otMessageInfo &aMessageInfo)
+otError receivePacket(int aFd, uint32_t aBoundNetifIndex, uint8_t *aPayload, uint16_t &aLength,
+                      otMessageInfo &aMessageInfo)
 {
     uint32_t            ifindex = gNetifIndex;
     struct sockaddr_in6 peerAddr;
@@ -228,6 +229,11 @@
         ifindex = peerAddr.sin6_scope_id;
     }
 
+    if (aBoundNetifIndex != 0 && ifindex != aBoundNetifIndex)
+    {
+        ExitNow(rval = -1);
+    }
+
     aMessageInfo.mIsHostInterface = (ifindex != gNetifIndex);
 
 exit:
@@ -322,6 +328,10 @@
     {
 #ifdef __linux__
         VerifyOrExit(setsockopt(fd, SOL_SOCKET, SO_BINDTODEVICE, nullptr, 0) == 0, error = OT_ERROR_FAILED);
+#elif defined(__NetBSD__)
+        struct in6_pktinfo packetInfo = {};
+        VerifyOrExit(setsockopt(fd, IPPROTO_IPV6, IPV6_PKTINFO, &packetInfo, sizeof(packetInfo)) == 0,
+                     error = OT_ERROR_FAILED);
 #else  // __NetBSD__ || __FreeBSD__ || __APPLE__
         unsigned int netifIndex = 0;
         VerifyOrExit(setsockopt(fd, IPPROTO_IPV6, IPV6_BOUND_IF, &netifIndex, sizeof(netifIndex)) == 0,
@@ -333,6 +343,11 @@
     {
 #ifdef __linux__
         VerifyOrExit(setsockopt(fd, SOL_SOCKET, SO_BINDTODEVICE, &gNetifName, strlen(gNetifName)) == 0,
+                     error = OT_ERROR_FAILED);
+#elif defined(__NetBSD__)
+        struct in6_pktinfo packetInfo = {};
+        packetInfo.ipi6_ifindex = gNetifIndex;
+        VerifyOrExit(setsockopt(fd, IPPROTO_IPV6, IPV6_PKTINFO, &packetInfo, sizeof(packetInfo)) == 0,
                      error = OT_ERROR_FAILED);
 #else  // __NetBSD__ || __FreeBSD__ || __APPLE__
         VerifyOrExit(setsockopt(fd, IPPROTO_IPV6, IPV6_BOUND_IF, &gNetifIndex, sizeof(gNetifIndex)) == 0,
@@ -352,6 +367,12 @@
         VerifyOrExit(setsockopt(fd, SOL_SOCKET, SO_BINDTODEVICE, otSysGetInfraNetifName(),
                                 strlen(otSysGetInfraNetifName())) == 0,
                      error = OT_ERROR_FAILED);
+#elif defined(__NetBSD__)
+        uint32_t backboneNetifIndex = otSysGetInfraNetifIndex();
+        struct in6_pktinfo packetInfo = {};
+        packetInfo.ipi6_ifindex = backboneNetifIndex;
+        VerifyOrExit(setsockopt(fd, IPPROTO_IPV6, IPV6_PKTINFO, &packetInfo, sizeof(packetInfo)) == 0,
+                     error = OT_ERROR_FAILED);
 #else  // __NetBSD__ || __FreeBSD__ || __APPLE__
         uint32_t backboneNetifIndex = otSysGetInfraNetifIndex();
         VerifyOrExit(setsockopt(fd, IPPROTO_IPV6, IPV6_BOUND_IF, &backboneNetifIndex, sizeof(backboneNetifIndex)) == 0,
@@ -397,7 +418,7 @@
     }
     else
     {
-#ifdef __APPLE__
+#if defined(__APPLE__) || defined(__NetBSD__)
         sin6.sin6_family = AF_UNSPEC;
 #else
         char      netifName[IFNAMSIZ];
@@ -431,7 +452,7 @@
     if (connect(fd, reinterpret_cast<struct sockaddr *>(&sin6), sizeof(sin6)) != 0)
     {
         int err = errno;
-#ifdef __APPLE__
+#if defined(__APPLE__) || defined(__NetBSD__)
         VerifyOrExit(err == EAFNOSUPPORT && isDisconnect);
 #endif
         ot::Posix::Udp::LogWarn("Failed to connect to [%s]:%u: %s",
@@ -651,7 +672,17 @@
             memset(&messageInfo, 0, sizeof(messageInfo));
             messageInfo.mSockPort = socket->mSockName.mPort;
 
-            if (OT_ERROR_NONE != receivePacket(fd, payload, length, messageInfo))
+            uint32_t boundNetifIndex = 0;
+            if (socket->mNetifId == OT_NETIF_THREAD_HOST)
+            {
+                boundNetifIndex = gNetifIndex;
+            }
+            else if (socket->mNetifId == OT_NETIF_BACKBONE)
+            {
+                boundNetifIndex = otSysGetInfraNetifIndex();
+            }
+
+            if (OT_ERROR_NONE != receivePacket(fd, boundNetifIndex, payload, length, messageInfo))
             {
                 continue;
             }
