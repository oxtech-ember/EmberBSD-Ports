$NetBSD$

Use the same BSD window layout and graphics interfaces on NetBSD.
Origin: EmberBSD (AI-assisted).

--- libobs/graphics/graphics-imports.c.orig
+++ libobs/graphics/graphics-imports.c
@@ -242,5 +242,5 @@
 	GRAPHICS_IMPORT_OPTIONAL(device_register_loss_callbacks);
 	GRAPHICS_IMPORT_OPTIONAL(device_unregister_loss_callbacks);
-#elif defined(__linux__) || defined(__FreeBSD__) || defined(__DragonFly__)
+#elif defined(__linux__) || defined(__FreeBSD__) || defined(__NetBSD__) || defined(__DragonFly__)
 	GRAPHICS_IMPORT(device_texture_create_from_dmabuf);
 	GRAPHICS_IMPORT(device_query_dmabuf_capabilities);
