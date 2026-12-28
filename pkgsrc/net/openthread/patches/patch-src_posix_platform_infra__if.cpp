$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/posix/platform/infra_if.cpp.orig
+++ src/posix/platform/infra_if.cpp
@@ -196,6 +196,18 @@
 
 const char InfraNetif::kLogModuleName[] = "InfraNetif";
 
+#if defined(__NetBSD__)
+static int BindIcmp6SocketToInterface(int aSocket, unsigned int aIfIndex)
+{
+    // NetBSD RFC 3542 packet information selects the outgoing interface.
+    // ReceiveIcmp6Message separately rejects packets from other interfaces.
+    struct in6_pktinfo packetInfo = {};
+
+    packetInfo.ipi6_ifindex = aIfIndex;
+    return setsockopt(aSocket, IPPROTO_IPV6, IPV6_PKTINFO, &packetInfo, sizeof(packetInfo));
+}
+#endif
+
 int InfraNetif::CreateIcmp6Socket(const char *aInfraIfName)
 {
     int                 sock;
@@ -247,7 +259,11 @@
         unsigned int ifIndex = if_nametoindex(aInfraIfName);
 
         VerifyOrDie(ifIndex != 0, OT_EXIT_INVALID_ARGUMENTS);
+#if defined(__NetBSD__)
+        rval = BindIcmp6SocketToInterface(sock, ifIndex);
+#else
         rval = setsockopt(sock, IPPROTO_IPV6, IPV6_BOUND_IF, &ifIndex, sizeof(ifIndex));
+#endif
     }
 #endif // __linux__
     VerifyOrDie(rval == 0, OT_EXIT_ERROR_ERRNO);
@@ -896,8 +912,12 @@
         // The ICMPv6 socket is bound to the interface by index, not by name.
         if (mInfraIfIcmp6Socket != -1)
         {
+#if defined(__NetBSD__)
+            VerifyOrDie(BindIcmp6SocketToInterface(mInfraIfIcmp6Socket, ifIndex) == 0, OT_EXIT_ERROR_ERRNO);
+#else
             VerifyOrDie(setsockopt(mInfraIfIcmp6Socket, IPPROTO_IPV6, IPV6_BOUND_IF, &ifIndex, sizeof(ifIndex)) == 0,
                         OT_EXIT_ERROR_ERRNO);
+#endif
         }
         SuccessOrDie(otBorderRoutingInit(gInstance, mInfraIfIndex, IsRunning()));
 #endif
