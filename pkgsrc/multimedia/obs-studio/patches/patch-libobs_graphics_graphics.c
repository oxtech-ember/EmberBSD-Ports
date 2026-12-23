$NetBSD$

Use the same BSD window layout and graphics interfaces on NetBSD.
Origin: EmberBSD (AI-assisted).

--- libobs/graphics/graphics.c.orig
+++ libobs/graphics/graphics.c
@@ -1413,5 +1413,5 @@
 }

-#if defined(__linux__) || defined(__FreeBSD__) || defined(__DragonFly__)
+#if defined(__linux__) || defined(__FreeBSD__) || defined(__NetBSD__) || defined(__DragonFly__)

 gs_texture_t *gs_texture_create_from_dmabuf(unsigned int width, unsigned int height, uint32_t drm_format,
