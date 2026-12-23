$NetBSD$

Query the physical memory size through HW_PHYSMEM64.

--- libobs/obs-nix.c.orig
+++ libobs/obs-nix.c
@@ -34,8 +34,8 @@
 #include <stdio.h>
 #include <unistd.h>
-#if defined(__FreeBSD__) || defined(__OpenBSD__)
+#if defined(__FreeBSD__) || defined(__OpenBSD__) || defined(__NetBSD__)
 #include <sys/sysctl.h>
 #endif
-#if !defined(__OpenBSD__)
+#if !defined(__OpenBSD__) && !defined(__NetBSD__)
 #include <sys/sysinfo.h>
 #endif
@@ -212,5 +212,5 @@
 static void log_memory_info(void)
 {
-#if defined(__OpenBSD__)
+#if defined(__OpenBSD__) || defined(__NetBSD__)
 	int mib[2];
 	size_t len;
