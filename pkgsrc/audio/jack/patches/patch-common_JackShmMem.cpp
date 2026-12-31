$NetBSD$

Avoid mlock on NetBSD/AArch64 while 11.2 kernels predating the L3
reference fix (EmberBSD ab89cc80ea8) are in use.

--- common/JackShmMem.cpp.orig
+++ common/JackShmMem.cpp
@@ -106,4 +106,12 @@
 }

+#if defined(__NetBSD__) && defined(__aarch64__)
+/* Locking shared segments can panic older 11.2 kernels even in non-RT mode. */
+void LockMemoryImp(void*, size_t) {}
+void UnlockMemoryImp(void*, size_t) {}
+void InitLockMemoryImp(void* ptr, size_t size) { memset(ptr, 0, size); }
+void LockAllMemory() { jack_info("Page locking is unavailable on this platform"); }
+void UnlockAllMemory() {}
+#else
 void LockMemoryImp(void* ptr, size_t size)
 {
@@ -152,4 +160,5 @@
 }

+#endif

 } // end of namespace
