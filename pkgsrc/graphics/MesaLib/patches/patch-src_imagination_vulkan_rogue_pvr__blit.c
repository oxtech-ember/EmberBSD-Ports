$NetBSD$

Keep aligned odd one-row SIPFv1 transfers on the normal GPU TQ path.
FAST_2D can reset these contexts. Split off the final texel instead.
Preserve unaligned and byte-sized transfer handling.
An image to buffer copy with an odd row length, or into an address that is
not 4 byte aligned, needs FAST_2D as well. Copy such a region row by row.
Origin: EmberBSD contributors (AI-assisted). SPDX-License-Identifier: MIT.
Not yet submitted upstream.

--- src/imagination/vulkan/rogue/pvr_blit.c.orig
+++ src/imagination/vulkan/rogue/pvr_blit.c
@@ -1073,6 +1073,39 @@ end_cmd_copy_buffer_to_image2:
    PVR_TRACE_END_TRANSFER(cmd_buffer);
 }
 
+/* Queue one image to buffer transfer. */
+static VkResult
+pvr_add_image_to_buffer_cmd(struct pvr_cmd_buffer *const cmd_buffer,
+                            const struct pvr_transfer_cmd_surface *src_surface,
+                            const VkRect2D *src_rect,
+                            const struct pvr_transfer_cmd_surface *dst_surface,
+                            const VkRect2D *dst_rect)
+{
+   struct pvr_transfer_cmd *transfer_cmd;
+   VkResult result;
+
+   /* TODO: See if we can allocate all the transfer cmds in one go. */
+   transfer_cmd = pvr_transfer_cmd_alloc(cmd_buffer);
+   if (!transfer_cmd)
+      return vk_error(cmd_buffer->device, VK_ERROR_OUT_OF_HOST_MEMORY);
+
+   transfer_cmd->sources[0].mappings[0].src_rect = *src_rect;
+   transfer_cmd->sources[0].mappings[0].dst_rect = *dst_rect;
+   transfer_cmd->sources[0].mapping_count++;
+
+   transfer_cmd->sources[0].surface = *src_surface;
+   transfer_cmd->source_count = 1;
+
+   transfer_cmd->dst = *dst_surface;
+   transfer_cmd->scissor = *dst_rect;
+
+   result = pvr_arch_cmd_buffer_add_transfer_cmd(cmd_buffer, transfer_cmd);
+   if (result != VK_SUCCESS)
+      vk_free(&cmd_buffer->vk.pool->alloc, transfer_cmd);
+
+   return result;
+}
+
 VkResult
 pvr_copy_image_to_buffer_region_format(struct pvr_cmd_buffer *const cmd_buffer,
                                        const struct pvr_image *const image,
@@ -1170,31 +1203,56 @@ pvr_copy_image_to_buffer_region_format(s
                                  region->imageSubresource.aspectMask);
 
       for (uint32_t j = region->imageOffset.z; j < max_depth_slice; j++) {
-         struct pvr_transfer_cmd *transfer_cmd;
-         VkResult result;
+         VkResult result = VK_SUCCESS;
 
-         /* TODO: See if we can allocate all the transfer cmds in one go. */
-         transfer_cmd = pvr_transfer_cmd_alloc(cmd_buffer);
-         if (!transfer_cmd)
-            return vk_error(cmd_buffer->device, VK_ERROR_OUT_OF_HOST_MEMORY);
-
-         transfer_cmd->sources[0].mappings[0].src_rect = src_rect;
-         transfer_cmd->sources[0].mappings[0].dst_rect = dst_rect;
-         transfer_cmd->sources[0].mapping_count++;
-
-         transfer_cmd->sources[0].surface = src_surface;
-         transfer_cmd->source_count = 1;
-
-         transfer_cmd->dst = dst_surface;
-         transfer_cmd->scissor = dst_rect;
-
-         result =
-            pvr_arch_cmd_buffer_add_transfer_cmd(cmd_buffer, transfer_cmd);
-         if (result != VK_SUCCESS) {
-            vk_free(&cmd_buffer->vk.pool->alloc, transfer_cmd);
-            return result;
+         /* The PBE cannot write a linear surface with an odd stride, or one
+          * that does not start on a 4 byte boundary. Such a surface of more
+          * than one row uses FAST_2D, which resets SIPFv1 contexts. Copy it
+          * row by row. A one-row surface takes any stride, so it gets an
+          * even one.
+          */
+         if (PVR_HAS_FEATURE(&cmd_buffer->device->pdevice->dev_info,
+                             simple_internal_parameter_format_v1) &&
+             ((dst_surface.stride > 1U && (dst_surface.stride & 1U)) ||
+              (dst_surface.dev_addr.addr & 3U))) {
+            const uint32_t width = dst_rect.extent.width;
+            const VkDeviceSize pitch =
+               (VkDeviceSize)dst_surface.stride *
+               vk_format_get_blocksize(dst_surface.vk_format);
+
+            for (uint32_t y = 0; y < dst_rect.extent.height; y++) {
+               struct pvr_transfer_cmd_surface row_surface = dst_surface;
+               VkRect2D row_src_rect = src_rect;
+               VkRect2D row_dst_rect = dst_rect;
+
+               row_surface.dev_addr.addr += y * pitch;
+               row_surface.width = width;
+               row_surface.height = 1;
+               row_surface.stride = width > 1U ? ALIGN_POT(width, 2U) : 1U;
+
+               row_src_rect.offset.y += y;
+               row_src_rect.extent.height = 1;
+               row_dst_rect.extent.height = 1;
+
+               result = pvr_add_image_to_buffer_cmd(cmd_buffer,
+                                                    &src_surface,
+                                                    &row_src_rect,
+                                                    &row_surface,
+                                                    &row_dst_rect);
+               if (result != VK_SUCCESS)
+                  break;
+            }
+         } else {
+            result = pvr_add_image_to_buffer_cmd(cmd_buffer,
+                                                 &src_surface,
+                                                 &src_rect,
+                                                 &dst_surface,
+                                                 &dst_rect);
          }
 
+         if (result != VK_SUCCESS)
+            return result;
+
          dst_surface.dev_addr.addr += buffer_slice_size;
 
          if (src_surface.mem_layout == PVR_MEMLAYOUT_3DTWIDDLED)
@@ -1481,6 +1539,18 @@ static VkResult pvr_cmd_copy_buffer_regi
          height = 1;
       }
 
+      /* Keep aligned one-row transfers on the normal GPU TQ path.
+       * Odd PBE strides select FAST_2D, which can reset SIPFv1 contexts.
+       * The next iteration handles the remaining texel.
+       */
+      if (PVR_HAS_FEATURE(&cmd_buffer->device->pdevice->dev_info,
+                          simple_internal_parameter_format_v1) &&
+          height == 1 && width > 1 && (width & 1U) && texel_width >= 4 &&
+          (is_fill || (src_align & 3U) == 0) &&
+          ((dst_addr.addr + offset + dst_offset) & 3U) == 0) {
+         width--;
+      }
+
       transfer_cmd = pvr_transfer_cmd_alloc(cmd_buffer);
       if (!transfer_cmd)
          return VK_ERROR_OUT_OF_HOST_MEMORY;
