$NetBSD: patch-fad-getad.c,v 1.2 2024/09/01 09:47:09 adam Exp $

Re-order includes to avoid bpf_program re-definition.

--- fad-getad.c.orig
+++ fad-getad.c
@@ -46,12 +46,6 @@
 #include <string.h>
 #include <ifaddrs.h>
 
-#include "pcap-int.h"
-
-#ifdef HAVE_OS_PROTO_H
-#include "os-proto.h"
-#endif
-
 /*
  * We don't do this on Solaris 11 and later, as it appears there aren't
  * any AF_PACKET addresses on interfaces, so we don't need this, and
@@ -60,6 +54,12 @@
  */
 #ifdef __linux__
 #include <netpacket/packet.h>
+#endif
+
+#include "pcap-int.h"
+
+#ifdef HAVE_OS_PROTO_H
+#include "os-proto.h"
 #endif
 
 /*
