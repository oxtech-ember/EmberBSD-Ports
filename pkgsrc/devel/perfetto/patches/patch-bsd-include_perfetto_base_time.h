$NetBSD: patch-third__party_perfetto_include_perfetto_base_time.h,v 1.31 2026/10/23 15:05:35 kikadf Exp $

* Part of patchset to build chromium on NetBSD
* Based on OpenBSD's chromium patches, and
  pkgsrc's qt5-qtwebengine patches

* Perfetto enables Linux interfaces on BSD. Use the clock probe on BSD
  and fall back to CLOCK_MONOTONIC when CLOCK_BOOTTIME is unavailable.

--- include/perfetto/base/time.h.orig
+++ include/perfetto/base/time.h
@@ -285,10 +285,11 @@
 inline TimeNanos GetBootTimeNs() {
-#if PERFETTO_BUILDFLAG(PERFETTO_OS_LINUX) || \
+#if (PERFETTO_BUILDFLAG(PERFETTO_OS_LINUX) && \
+     !PERFETTO_BUILDFLAG(PERFETTO_OS_BSD)) || \
     PERFETTO_BUILDFLAG(PERFETTO_OS_ANDROID)
   // Skip the probe below as Linux has CLOCK_BOOTTIME since 2.6.39.
   // See https://github.com/torvalds/linux/commit/7fdd7f89006d.
   return GetTimeInternalNs(CLOCK_BOOTTIME);
-#else
+#elif defined(CLOCK_BOOTTIME)
   // Determine if CLOCK_BOOTTIME is available on the first call.
   static const clockid_t kBootTimeClockSource = [] {
     struct timespec ts = {};
@@ -296,6 +297,8 @@
     return res == 0 ? CLOCK_BOOTTIME : kWallTimeClockSource;
   }();
   return GetTimeInternalNs(kBootTimeClockSource);
+#else
+  return GetTimeInternalNs(kWallTimeClockSource);
 #endif
 }
 
@@ -304,7 +307,7 @@
 }
 
 inline TimeNanos GetWallTimeRawNs() {
-#if (PERFETTO_BUILDFLAG(PERFETTO_OS_FREEBSD))
+#if (PERFETTO_BUILDFLAG(PERFETTO_OS_BSD))
   // Note: CLOCK_MONOTONIC_RAW is a Linux extension.
   // FreeBSD doesn't implement it and its CLOCK_MONOTONIC_FAST
   // doesnt implement the same semantics as CLOCK_MONOTONIC_RAW.
