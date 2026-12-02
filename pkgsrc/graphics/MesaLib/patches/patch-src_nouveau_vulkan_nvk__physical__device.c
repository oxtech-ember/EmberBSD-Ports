$NetBSD$

Use the device-number header selected by Mesa on the target system.

Origin: EmberBSD (AI-assisted). Local patch for Mesa 26.3.1.

--- src/nouveau/vulkan/nvk_physical_device.c.orig
+++ src/nouveau/vulkan/nvk_physical_device.c
@@ -31,7 +31,13 @@
 #include "vk_shader_module.h"
 #include "vulkan/wsi/wsi_common.h"
 
+#include <sys/types.h>
+#ifdef MAJOR_IN_MKDEV
+#include <sys/mkdev.h>
+#endif
+#ifdef MAJOR_IN_SYSMACROS
 #include <sys/sysmacros.h>
+#endif
 
 #include "nv_push.h"
 #include "cl90c0.h"
