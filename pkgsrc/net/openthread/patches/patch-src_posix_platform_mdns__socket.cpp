$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/posix/platform/mdns_socket.cpp.orig
+++ src/posix/platform/mdns_socket.cpp
@@ -548,7 +548,7 @@
     struct msghdr                msg;
     alignas(struct cmsghdr) char cmsgBuffer[1024];
     ssize_t                      rval;
-#ifdef __linux__
+#if defined(__linux__) || defined(__NetBSD__)
     int ifIndex = -1;
 #endif
 
@@ -583,7 +583,7 @@
 
     VerifyOrExit(length > 0);
 
-#ifdef __linux__
+#if defined(__linux__) || defined(__NetBSD__)
     ifIndex = -1;
 
     for (struct cmsghdr *cmsg = CMSG_FIRSTHDR(&msg); cmsg != nullptr; cmsg = CMSG_NXTHDR(&msg, cmsg))
@@ -610,7 +610,11 @@
         }
     }
 
+#ifdef __linux__
     VerifyOrExit(ifIndex == static_cast<int>(mInfraIfIndex) || IsLoopbackInterface(ifIndex));
+#else
+    VerifyOrExit(ifIndex == static_cast<int>(mInfraIfIndex));
+#endif
 #endif
 
     switch (aMsgType)
@@ -1067,6 +1071,14 @@
 
 #ifdef __linux__
     SuccessOrExit(error = SetSocketOption<int>(fd, IPPROTO_IP, IP_PKTINFO, 1, "IP_PKTINFO"));
+#elif defined(__NetBSD__)
+    {
+        struct in_pktinfo packetInfo = {};
+
+        packetInfo.ipi_ifindex = aInfraIfIndex;
+        SuccessOrExit(error = SetSocketOption<struct in_pktinfo>(fd, IPPROTO_IP, IP_PKTINFO, packetInfo, "IP_PKTINFO"));
+        SuccessOrExit(error = SetSocketOption<int>(fd, IPPROTO_IP, IP_RECVPKTINFO, 1, "IP_RECVPKTINFO"));
+    }
 #else
     {
         int ifindex = static_cast<int>(aInfraIfIndex);
@@ -1080,6 +1092,7 @@
     SuccessOrExit(error = SetSocketOption<uint8_t>(fd, IPPROTO_IP, IP_MULTICAST_LOOP, 1, "IP_MULTICAST_LOOP"));
     SuccessOrExit(error = SetReuseAddrPortOptions(fd));
 
+#if defined(__linux__)
     {
         struct ip_mreqn mreqn;
 
@@ -1090,6 +1103,23 @@
         SuccessOrExit(
             error = SetSocketOptionValue(fd, IPPROTO_IP, IP_MULTICAST_IF, &mreqn, sizeof(mreqn), "IP_MULTICAST_IF"));
     }
+#elif defined(__NetBSD__)
+    {
+        uint32_t ifindex = htonl(aInfraIfIndex);
+
+        SuccessOrExit(error = SetSocketOption<uint32_t>(fd, IPPROTO_IP, IP_MULTICAST_IF, ifindex, "IP_MULTICAST_IF"));
+    }
+#else
+    {
+        struct ip_mreqn mreqn;
+
+        memset(&mreqn, 0, sizeof(mreqn));
+        mreqn.imr_multiaddr.s_addr = inet_addr("224.0.0.251");
+        mreqn.imr_ifindex          = aInfraIfIndex;
+        SuccessOrExit(
+            error = SetSocketOptionValue(fd, IPPROTO_IP, IP_MULTICAST_IF, &mreqn, sizeof(mreqn), "IP_MULTICAST_IF"));
+    }
+#endif
 
     memset(&addr, 0, sizeof(addr));
     addr.sin_family      = AF_INET;
@@ -1113,6 +1143,45 @@
 
 otError MdnsSocket::JoinOrLeaveIp4MulticastGroup(bool aJoin, uint32_t aInfraIfIndex)
 {
+#if defined(__NetBSD__)
+    struct ip_mreq mreq;
+    struct ifaddrs *ifAddrs = nullptr;
+    char ifName[IF_NAMESIZE];
+
+    memset(&mreq, 0, sizeof(mreq));
+    memcpy(&mreq.imr_multiaddr.s_addr, &mMulticastIp4Address, sizeof(otIp4Address));
+    VerifyOrExit(if_indextoname(aInfraIfIndex, ifName) != nullptr);
+    VerifyOrExit(getifaddrs(&ifAddrs) == 0);
+
+    for (struct ifaddrs *addr = ifAddrs; addr != nullptr; addr = addr->ifa_next)
+    {
+        if (addr->ifa_name != nullptr && strcmp(addr->ifa_name, ifName) == 0 && addr->ifa_addr != nullptr &&
+            addr->ifa_addr->sa_family == AF_INET)
+        {
+            mreq.imr_interface = reinterpret_cast<struct sockaddr_in *>(addr->ifa_addr)->sin_addr;
+            break;
+        }
+    }
+
+    freeifaddrs(ifAddrs);
+    ifAddrs = nullptr;
+    VerifyOrExit(mreq.imr_interface.s_addr != htonl(INADDR_ANY));
+
+    if (aJoin)
+    {
+        setsockopt(mFd4, IPPROTO_IP, IP_DROP_MEMBERSHIP, &mreq, sizeof(mreq));
+    }
+
+    return SetSocketOption(mFd4, IPPROTO_IP, aJoin ? IP_ADD_MEMBERSHIP : IP_DROP_MEMBERSHIP, mreq,
+                           "IP_ADD/DROP_MEMBERSHIP");
+
+exit:
+    if (ifAddrs != nullptr)
+    {
+        freeifaddrs(ifAddrs);
+    }
+    return OT_ERROR_NONE;
+#else
     struct ip_mreqn mreqn;
 
     memset(&mreqn, 0, sizeof(mreqn));
@@ -1128,6 +1197,7 @@
 
     return SetSocketOption(mFd4, IPPROTO_IP, aJoin ? IP_ADD_MEMBERSHIP : IP_DROP_MEMBERSHIP, mreqn,
                            "IP_ADD/DROP_MEMBERSHIP");
+#endif
 }
 
 void MdnsSocket::CloseIp4Socket(void)
@@ -1151,6 +1221,15 @@
 
 #ifdef __linux__
     SuccessOrExit(error = SetSocketOption<int>(fd, IPPROTO_IPV6, IPV6_RECVPKTINFO, 1, "IPV6_RECVPKTINFO"));
+#elif defined(__NetBSD__)
+    {
+        struct in6_pktinfo packetInfo = {};
+
+        packetInfo.ipi6_ifindex = aInfraIfIndex;
+        SuccessOrExit(error = SetSocketOption<struct in6_pktinfo>(fd, IPPROTO_IPV6, IPV6_PKTINFO, packetInfo,
+                                                                  "IPV6_PKTINFO"));
+        SuccessOrExit(error = SetSocketOption<int>(fd, IPPROTO_IPV6, IPV6_RECVPKTINFO, 1, "IPV6_RECVPKTINFO"));
+    }
 #else
     SuccessOrExit(error = SetSocketOption<int>(fd, IPPROTO_IPV6, IPV6_BOUND_IF, ifindex, "IPV6_BOUND_IF"));
 #endif
