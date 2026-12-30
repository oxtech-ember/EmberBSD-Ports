$NetBSD$

Use the native NetBSD process table and public headers.

--- src/ProcessResolver.cpp.orig
+++ src/ProcessResolver.cpp
@@ -221,7 +221,9 @@
 #	include <kvm.h>
 #	include <paths.h>
 #	include <sys/sysctl.h>
-#	include <sys/user.h>
+# if !defined(__NetBSD__)
+#  include <sys/user.h>
+# endif
 
 bool kvm_cleanup(kvm_t *kd) {
 	if (kvm_close(kd) == -1) {
@@ -251,7 +253,7 @@
 
 	int n_procs;
 #	if defined(__NetBSD__)
-	struct kinfo_proc *procs_info = kvm_getprocs(kd, KERN_PROC_ALL, 0, &n_procs);
+	struct kinfo_proc2 *procs_info = kvm_getproc2(kd, KERN_PROC_ALL, 0, sizeof(*procs_info), &n_procs);
 #	elif defined(__OpenBSD__)
 	struct kinfo_proc *procs_info = kvm_getprocs(kd, KERN_PROC_ALL, 0, sizeof(*procs_info), &n_procs);
 #	else
