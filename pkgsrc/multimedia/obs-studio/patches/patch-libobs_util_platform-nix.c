$NetBSD$

Use the NetBSD kernel interfaces for process paths and memory statistics.

--- libobs/util/platform-nix.c.orig
+++ libobs/util/platform-nix.c
@@ -49,5 +49,8 @@
 #include <sys/resource.h>
 #endif
-#if !defined(__OpenBSD__)
+#if defined(__NetBSD__)
+#include <sys/param.h>
+#include <sys/sysctl.h>
+#elif !defined(__OpenBSD__)
 #include <sys/sysinfo.h>
 #endif
@@ -356,4 +359,11 @@
 	}
 	count = pathlen;
+#elif defined(__NetBSD__)
+	int mib[] = {CTL_KERN, KERN_PROC_ARGS, getpid(), KERN_PROC_PATHNAME};
+	size_t pathlen = sizeof(exe);
+	if (sysctl(mib, __arraycount(mib), exe, &pathlen, NULL, 0) == -1 ||
+	    pathlen == 0 || pathlen > sizeof(exe) || exe[pathlen - 1] != 0)
+		return NULL;
+	ssize_t count = (ssize_t)pathlen - 1;
 #elif defined(__OpenBSD__)
 	ssize_t count = os_openbsd_get_executable_path(exe);
@@ -945,5 +955,41 @@
 }

-#ifdef __FreeBSD__
+#ifdef __NetBSD__
+static uint64_t os_pages_to_bytes(long pages)
+{
+	long size = sysconf(_SC_PAGESIZE);
+	return pages > 0 && size > 0 ? (uint64_t)pages * (uint64_t)size : 0;
+}
+
+uint64_t os_get_sys_free_size(void)
+{
+	return os_pages_to_bytes(sysconf(_SC_AVPHYS_PAGES));
+}
+
+bool os_get_proc_memory_usage(os_proc_memory_usage_t *usage)
+{
+	struct kinfo_proc2 info;
+	size_t size = sizeof(info);
+	int mib[] = {CTL_KERN, KERN_PROC2, KERN_PROC_PID, getpid(), sizeof(info), 1};
+
+	if (sysctl(mib, __arraycount(mib), &info, &size, NULL, 0) == -1 || size != sizeof(info))
+		return false;
+	usage->resident_size = os_pages_to_bytes(info.p_vm_rssize);
+	usage->virtual_size = os_pages_to_bytes(info.p_vm_msize);
+	return true;
+}
+
+uint64_t os_get_proc_resident_size(void)
+{
+	os_proc_memory_usage_t usage;
+	return os_get_proc_memory_usage(&usage) ? usage.resident_size : 0;
+}
+
+uint64_t os_get_proc_virtual_size(void)
+{
+	os_proc_memory_usage_t usage;
+	return os_get_proc_memory_usage(&usage) ? usage.virtual_size : 0;
+}
+#elif defined(__FreeBSD__)
 uint64_t os_get_sys_free_size(void)
 {
@@ -1068,5 +1114,7 @@
 	total_memory_initialized = true;

-#ifndef __OpenBSD__
+#ifdef __NetBSD__
+	total_memory = os_pages_to_bytes(sysconf(_SC_PHYS_PAGES));
+#elif !defined(__OpenBSD__)
 	struct sysinfo info;
 	if (sysinfo(&info) < 0)
