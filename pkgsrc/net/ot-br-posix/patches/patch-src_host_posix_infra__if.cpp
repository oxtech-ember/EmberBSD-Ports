$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/host/posix/infra_if.cpp.orig
+++ src/host/posix/infra_if.cpp
@@ -310,6 +310,12 @@
 
 #ifdef __linux__
     rval = setsockopt(sock, SOL_SOCKET, SO_BINDTODEVICE, aInfraIfName, strlen(aInfraIfName));
+#elif defined(__NetBSD__)
+    unsigned int       ifIndex = if_nametoindex(aInfraIfName);
+    struct in6_pktinfo packetInfo = {};
+    VerifyOrDie(ifIndex != 0, strerror(errno));
+    packetInfo.ipi6_ifindex = ifIndex;
+    rval = setsockopt(sock, IPPROTO_IPV6, IPV6_PKTINFO, &packetInfo, sizeof(packetInfo));
 #else  // __NetBSD__ || __FreeBSD__ || __APPLE__
     rval = setsockopt(sock, IPPROTO_IPV6, IPV6_BOUND_IF, aInfraIfName, strlen(aInfraIfName));
 #endif // __linux__
