$NetBSD$

NetBSD requires mmap to declare future access when PaX restricts mprotect.
Keep reserved pages inaccessible until the allocator commits them.

--- src/prim/unix/prim.c.orig
+++ src/prim/unix/prim.c
@@ -647,6 +647,8 @@ static void* unix_mmap(void* addr, size_t
   }
   #if defined(PROT_MAX)
   protect_flags |= PROT_MAX(PROT_READ | PROT_WRITE); // BSD
+  #elif defined(__NetBSD__) && defined(PROT_MPROTECT)
+  protect_flags |= PROT_MPROTECT(PROT_READ | PROT_WRITE);
   #endif
   // huge page allocation
   #if MI_OS_HAS_HUGE_PAGES
