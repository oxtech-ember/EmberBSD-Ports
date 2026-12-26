$NetBSD$

Preserve basic NetBSD support from https://github.com/pytorch/cpuinfo/pull/315.

Provide the public ISA object on NetBSD ARM. Initialization still returns
false until a topology backend is available. Advertise no optional features.

--- src/init.c.orig
+++ src/init.c
@@ -11,6 +11,10 @@
 #ifdef __APPLE__
 #include "TargetConditionals.h"
 #endif
+
+#if defined(__NetBSD__) && (CPUINFO_ARCH_ARM || CPUINFO_ARCH_ARM64)
+struct cpuinfo_arm_isa cpuinfo_isa = {0};
+#endif
 
 #if defined(_WIN32) || defined(__CYGWIN__)
 static INIT_ONCE init_guard = INIT_ONCE_STATIC_INIT;
@@ -24,7 +28,7 @@
 #if CPUINFO_ARCH_X86 || CPUINFO_ARCH_X86_64
 #if defined(__MACH__) && defined(__APPLE__)
 	pthread_once(&init_guard, &cpuinfo_x86_mach_init);
-#elif defined(__FreeBSD__)
+#elif defined(__FreeBSD__) || defined(__NetBSD__)
 	pthread_once(&init_guard, &cpuinfo_x86_freebsd_init);
 #elif defined(__linux__)
 	pthread_once(&init_guard, &cpuinfo_x86_linux_init);
