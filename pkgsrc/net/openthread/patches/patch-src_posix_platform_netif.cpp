$NetBSD$

Use the NetBSD IPv6 multicast membership API.
Origin: EmberBSD contributors (AI-assisted).

--- src/posix/platform/netif.cpp.orig
+++ src/posix/platform/netif.cpp
@@ -100,7 +100,11 @@
 #include <sys/select.h>
 #include <sys/socket.h>
 #include <sys/stat.h>
+#ifdef __NetBSD__
+#include <sys/sysctl.h>
+#endif
 #include <sys/types.h>
+#include <time.h>
 #include <unistd.h>
 
 #if defined(__APPLE__) || defined(__NetBSD__) || defined(__FreeBSD__)
@@ -243,17 +247,6 @@
 #define OPENTHREAD_POSIX_USE_MLD_MONITOR 1
 #endif // defined(RTM_NEWMADDR) || defined(__NetBSD__)
 
-// some platforms (like NetBSD) do not have RTM_NEWMADDR/RTM_DELMADDR messages, and they ALSO lack
-// working MLDv2 support.  for those platforms, we must tell the OpenThread interface to
-// pass ALL multicast packets up; the kernel's IPv6 will filter and drop those that have no listeners
-#define OPENTHREAD_POSIX_MULTICAST_PROMISCUOUS_REQUIRED 0
-#if !OPENTHREAD_POSIX_USE_MLD_MONITOR
-#if defined(__NetBSD__)
-#undef OPENTHREAD_POSIX_MULTICAST_PROMISCUOUS_REQUIRED
-#define OPENTHREAD_POSIX_MULTICAST_PROMISCUOUS_REQUIRED 1
-#endif
-#endif
-
 #if defined(__NetBSD__) || defined(__FreeBSD__)
 static otError destroyTunnel(void);
 #endif
@@ -261,6 +254,11 @@
 static int sTunFd     = -1; ///< Used to exchange IPv6 packets.
 static int sIpFd      = -1; ///< Used to manage IPv6 stack on Thread interface.
 static int sNetlinkFd = -1; ///< Used to receive netlink events.
+#ifdef __NetBSD__
+static otIp6Address sHostMulticastGroups[OPENTHREAD_CONFIG_IP6_MAX_EXT_MCAST_ADDRS];
+static size_t       sHostMulticastGroupCount = 0;
+static timespec     sLastHostMulticastPoll = {};
+#endif
 #if OPENTHREAD_POSIX_USE_MLD_MONITOR
 static int sMLDMonitorFd = -1; ///< Used to receive MLD events.
 #endif
@@ -2973,6 +2971,156 @@
            (memcmp(aAddress.s6_addr, kSolicitedNodePrefix, sizeof(kSolicitedNodePrefix)) == 0) ||
            (memcmp(aAddress.s6_addr, kNodeInfoPrefix, sizeof(kNodeInfoPrefix)) == 0);
 }
+
+#ifdef __NetBSD__
+static bool HostMulticastGroupContains(const otIp6Address *aGroups, size_t aCount, const otIp6Address &aAddress)
+{
+    for (size_t i = 0; i < aCount; i++)
+    {
+        if (memcmp(&aGroups[i], &aAddress, sizeof(aAddress)) == 0)
+        {
+            return true;
+        }
+    }
+
+    return false;
+}
+
+// NetBSD does not emit RTM_NEWMADDR/RTM_DELMADDR. Its read-only
+// net.inet6.multicast.<ifindex> sysctl provides the interface membership list.
+// Poll it because there is no notification API for changes to that sysctl.
+static void UpdateHostMulticastGroups(otInstance *aInstance)
+{
+    static int  sMib[4];
+    static bool sMibInitialized = false;
+    static bool sMibWarned      = false;
+
+    struct timespec now;
+    int64_t         elapsed;
+    size_t          mibLength;
+    size_t          dataLength = 0;
+    uint8_t        *data = nullptr;
+    otIp6Address    current[OPENTHREAD_CONFIG_IP6_MAX_EXT_MCAST_ADDRS];
+    size_t          currentCount = 0;
+    const size_t    recordLength = 2 * sizeof(struct in6_addr) + sizeof(uint32_t);
+
+    if (clock_gettime(CLOCK_MONOTONIC, &now) != 0)
+    {
+        return;
+    }
+
+    elapsed = (static_cast<int64_t>(now.tv_sec) - static_cast<int64_t>(sLastHostMulticastPoll.tv_sec)) * 1000000000 +
+              static_cast<int64_t>(now.tv_nsec) - static_cast<int64_t>(sLastHostMulticastPoll.tv_nsec);
+    if (sLastHostMulticastPoll.tv_sec != 0 && elapsed < 250000000)
+    {
+        return;
+    }
+    sLastHostMulticastPoll = now;
+
+    if (!sMibInitialized)
+    {
+        mibLength = 3;
+        if (sysctlnametomib("net.inet6.multicast", sMib, &mibLength) != 0 || mibLength != 3)
+        {
+            if (!sMibWarned)
+            {
+                LogWarn("Cannot resolve NetBSD IPv6 multicast membership sysctl (%d)", errno);
+                sMibWarned = true;
+            }
+            return;
+        }
+        sMibInitialized = true;
+    }
+
+    sMib[3] = static_cast<int>(gNetifIndex);
+    data = static_cast<uint8_t *>(asysctl(sMib, 4, &dataLength));
+    if (data == nullptr && dataLength != 0)
+    {
+        LogWarn("Cannot read NetBSD IPv6 multicast memberships (%d)", errno);
+        ExitNow();
+    }
+    if (dataLength % recordLength != 0)
+    {
+        LogWarn("Invalid NetBSD IPv6 multicast membership data size (%zu)", dataLength);
+        ExitNow();
+    }
+
+    for (size_t offset = 0; offset < dataLength; offset += recordLength)
+    {
+        struct in6_addr group;
+        otIp6Address   address;
+
+        memcpy(&group, data + offset + sizeof(struct in6_addr), sizeof(group));
+        if (IN6_IS_ADDR_MC_LINKLOCAL(&group))
+        {
+            group.s6_addr[2] = 0;
+            group.s6_addr[3] = 0;
+        }
+        if (IsKernelJoinedMulticastGroup(group))
+        {
+            continue;
+        }
+
+        ReadIp6AddressFrom(&group, address);
+        if (HostMulticastGroupContains(current, currentCount, address))
+        {
+            continue;
+        }
+        if (currentCount == OPENTHREAD_CONFIG_IP6_MAX_EXT_MCAST_ADDRS)
+        {
+            LogWarn("NetBSD interface has more host multicast groups than OpenThread's external pool");
+            break;
+        }
+        current[currentCount++] = address;
+    }
+
+    for (size_t i = 0; i < sHostMulticastGroupCount;)
+    {
+        if (HostMulticastGroupContains(current, currentCount, sHostMulticastGroups[i]))
+        {
+            i++;
+            continue;
+        }
+
+        otError error = otIp6UnsubscribeMulticastAddress(aInstance, &sHostMulticastGroups[i]);
+        if (error == OT_ERROR_NONE || error == OT_ERROR_NOT_FOUND)
+        {
+            memmove(&sHostMulticastGroups[i], &sHostMulticastGroups[i + 1],
+                    (sHostMulticastGroupCount - i - 1) * sizeof(sHostMulticastGroups[0]));
+            sHostMulticastGroupCount--;
+        }
+        else
+        {
+            logAddrEvent(/* isAdd */ false, sHostMulticastGroups[i], error);
+            i++;
+        }
+    }
+
+    for (size_t i = 0; i < currentCount; i++)
+    {
+        if (HostMulticastGroupContains(sHostMulticastGroups, sHostMulticastGroupCount, current[i]))
+        {
+            continue;
+        }
+
+        otError error = otIp6SubscribeMulticastAddress(aInstance, &current[i]);
+        if (error == OT_ERROR_NONE || error == OT_ERROR_ALREADY)
+        {
+            if (sHostMulticastGroupCount < OPENTHREAD_CONFIG_IP6_MAX_EXT_MCAST_ADDRS)
+            {
+                sHostMulticastGroups[sHostMulticastGroupCount++] = current[i];
+            }
+        }
+        else
+        {
+            logAddrEvent(/* isAdd */ true, current[i], error);
+        }
+    }
+
+exit:
+    free(data);
+}
+#endif // __NetBSD__
 
 static void processNetifAddrEvent(otInstance *aInstance, struct rt_msghdr *rtm)
 {
@@ -4069,9 +4217,6 @@
     otNat64SetReceiveIp4Callback(gInstance, processReceive, gInstance);
 #endif
     otIp6SetAddressCallback(gInstance, processAddressChange, gInstance);
-#if OPENTHREAD_POSIX_MULTICAST_PROMISCUOUS_REQUIRED
-    otIp6SetMulticastPromiscuousEnabled(aInstance, true);
-#endif
 #if OPENTHREAD_CONFIG_NAT64_TRANSLATOR_ENABLE
     nat64Init();
 #endif
@@ -4096,7 +4241,10 @@
         sTunFd = -1;
 
 #if defined(__NetBSD__) || defined(__FreeBSD__)
-        destroyTunnel();
+        if (destroyTunnel() != OT_ERROR_NONE)
+        {
+            LogWarn("Failed to destroy tunnel interface %s", gNetifName);
+        }
 #endif
     }
 
@@ -4167,6 +4315,13 @@
 #if OPENTHREAD_POSIX_USE_MLD_MONITOR
     ot::Posix::Mainloop::AddToReadFdSet(sMLDMonitorFd, *aContext);
     ot::Posix::Mainloop::AddToErrorFdSet(sMLDMonitorFd, *aContext);
+#endif
+#ifdef __NetBSD__
+    if (aContext->mTimeout.tv_sec > 0 || aContext->mTimeout.tv_usec > 250000)
+    {
+        aContext->mTimeout.tv_sec  = 0;
+        aContext->mTimeout.tv_usec = 250000;
+    }
 #endif
 
 exit:
@@ -4227,6 +4382,9 @@
         processMLDEvent(gInstance);
     }
 #endif
+#ifdef __NetBSD__
+    UpdateHostMulticastGroups(gInstance);
+#endif
 
 exit:
     return;
