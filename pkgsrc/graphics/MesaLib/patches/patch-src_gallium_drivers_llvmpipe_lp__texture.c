Origin: EmberBSD; AI-assisted Mesa 26.2.5 POSIX PRIME import repair.
Status: local; not submitted upstream.

Use the existing POSIX DMA-BUF mapping and release path without requiring
Linux UDMABUF allocation. Keep Linux allocation and export guards unchanged.
Keep the upstream cleanup if displaytarget creation fails.
Original Mesa licenses and authorship remain unchanged.

--- src/gallium/drivers/llvmpipe/lp_texture.c.orig
+++ src/gallium/drivers/llvmpipe/lp_texture.c
@@ -47,6 +47,7 @@
 #include "util/u_transfer.h"
 
 #if DETECT_OS_POSIX
+#include <unistd.h>
 #include "util/os_mman.h"
 #endif
 
@@ -608,7 +609,7 @@
       }
    }
 
-#if defined(HAVE_LIBDRM) && defined(HAVE_LINUX_UDMABUF_H)
+#if defined(HAVE_LIBDRM) && DETECT_OS_POSIX
    if (lpr->dmabuf_alloc)
       pscreen->free_memory_fd(pscreen, (struct pipe_memory_allocation*)lpr->dmabuf_alloc);
 #endif
@@ -776,7 +777,7 @@
    lpr->size_required = lpr->sample_stride;
 
    if (whandle->type != WINSYS_HANDLE_TYPE_UNBACKED) {
-#if defined(HAVE_LIBDRM) && defined(HAVE_LINUX_UDMABUF_H)
+#if defined(HAVE_LIBDRM) && DETECT_OS_POSIX
       struct llvmpipe_memory_allocation *alloc;
       uint64_t size;
       /* Not all winsys implement displaytarget_create_mapped so we need to check
@@ -1406,7 +1407,7 @@
 }
 
 
-#if defined(HAVE_LIBDRM) && defined(HAVE_LINUX_UDMABUF_H)
+#if defined(HAVE_LIBDRM) && DETECT_OS_POSIX
 static void
 llvmpipe_dmabuf_free(struct llvmpipe_memory_allocation *alloc)
 {
@@ -1442,6 +1443,9 @@
    return true;
 }
 
+#endif
+
+#if defined(HAVE_LIBDRM) && defined(HAVE_LINUX_UDMABUF_H)
 static bool
 llvmpipe_dmabuf_alloc(struct llvmpipe_screen *screen,
                        size_t size,
@@ -1574,7 +1578,7 @@
    if (dup_fd < 0)
       goto fail;
 
-#if defined(HAVE_LIBDRM) && defined(HAVE_LINUX_UDMABUF_H)
+#if defined(HAVE_LIBDRM) && DETECT_OS_POSIX
    if (dmabuf) {
       if (!llvmpipe_dmabuf_import(dup_fd, alloc))
          goto fail;
@@ -1609,7 +1613,7 @@
       os_free_fd(alloc->cpu_addr);
       close(alloc->fd);
    }
-#if defined(HAVE_LIBDRM) && defined(HAVE_LINUX_UDMABUF_H)
+#if defined(HAVE_LIBDRM) && DETECT_OS_POSIX
    else {
       llvmpipe_dmabuf_free(alloc);
    }
