$NetBSD$

Build the NetBSD platform with common Ports dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- src/posix/platform/resolver.cpp.orig
+++ src/posix/platform/resolver.cpp
@@ -545,7 +545,14 @@
                 ExitNow();
             }
 
+#ifdef __NetBSD__
+            struct in6_pktinfo packetInfo = {};
+
+            packetInfo.ipi6_ifindex = ifIndex;
+            rval = setsockopt(fd, IPPROTO_IPV6, IPV6_PKTINFO, &packetInfo, sizeof(packetInfo));
+#else
             rval = setsockopt(fd, IPPROTO_IPV6, IPV6_BOUND_IF, &ifIndex, sizeof(ifIndex));
+#endif
         }
 #endif // __linux__
 
