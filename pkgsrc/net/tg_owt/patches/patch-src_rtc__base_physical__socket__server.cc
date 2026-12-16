# Report IPv4 ECN reception as unsupported if the socket API lacks IP_RECVTOS.
# Keep IPv6 traffic class reception available on these systems.
# Origin: EmberBSD (AI-assisted).
--- src/rtc_base/physical_socket_server.cc.orig
+++ src/rtc_base/physical_socket_server.cc
@@ -819,8 +819,13 @@
         *slevel = IPPROTO_IPV6;
         *sopt = IPV6_RECVTCLASS;
       } else {
+#if defined(IP_RECVTOS)
         *slevel = IPPROTO_IP;
         *sopt = IP_RECVTOS;
+#else
+        RTC_LOG(LS_WARNING) << "IPv4 Socket::OPT_RECV_ECN not supported.";
+        return -1;
+#endif
       }
       break;
 #else
