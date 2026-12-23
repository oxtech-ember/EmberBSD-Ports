$NetBSD$

Use the same BSD window layout and graphics interfaces on NetBSD.
Origin: EmberBSD (AI-assisted).

--- libobs/graphics/graphics.h.orig
+++ libobs/graphics/graphics.h
@@ -483,5 +483,5 @@
 #elif defined(__APPLE__)
 	__unsafe_unretained id view;
-#elif defined(__linux__) || defined(__FreeBSD__)
+#elif defined(__linux__) || defined(__FreeBSD__) || defined(__NetBSD__)
 	/* I'm not sure how portable defining id to uint32_t is. */
 	uint32_t id;
@@ -888,5 +888,5 @@
 EXPORT void gs_unregister_loss_callbacks(void *data);

-#elif defined(__linux__) || defined(__FreeBSD__) || defined(__DragonFly__)
+#elif defined(__linux__) || defined(__FreeBSD__) || defined(__NetBSD__) || defined(__DragonFly__)

 EXPORT gs_texture_t *gs_texture_create_from_dmabuf(unsigned int width, unsigned int height, uint32_t drm_format,
