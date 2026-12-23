$NetBSD$

Use the same BSD window layout and graphics interfaces on NetBSD.
Origin: EmberBSD (AI-assisted).

--- libobs/graphics/device-exports.h.orig
+++ libobs/graphics/device-exports.h
@@ -139,5 +139,5 @@
 #endif

-#if defined(__linux__) || defined(__FreeBSD__) || defined(__DragonFly__)
+#if defined(__linux__) || defined(__FreeBSD__) || defined(__NetBSD__) || defined(__DragonFly__)

 EXPORT gs_texture_t *device_texture_create_from_dmabuf(gs_device_t *device, unsigned int width, unsigned int height,
