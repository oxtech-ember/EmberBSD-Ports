$NetBSD$

Use the same BSD window layout and graphics interfaces on NetBSD.
Origin: EmberBSD (AI-assisted).

--- libobs/graphics/graphics-internal.h.orig
+++ libobs/graphics/graphics-internal.h
@@ -260,5 +260,5 @@
 	void (*device_register_loss_callbacks)(gs_device_t *device, const struct gs_device_loss *callbacks);
 	void (*device_unregister_loss_callbacks)(gs_device_t *device, void *data);
-#elif defined(__linux__) || defined(__FreeBSD__) || defined(__DragonFly__)
+#elif defined(__linux__) || defined(__FreeBSD__) || defined(__NetBSD__) || defined(__DragonFly__)
 	struct gs_texture *(*device_texture_create_from_dmabuf)(gs_device_t *device, unsigned int width,
 								unsigned int height, uint32_t drm_format,
