$NetBSD$

An application can create a timestamp query pool although the queue has no
timestamp bits.  Qt does.  The pool type fell into UNREACHABLE, so the
result of vkCreateQueryPool was undefined.  Give it the storage of an
occlusion pool.
Origin: EmberBSD, AI-assisted; not submitted upstream.

--- src/imagination/vulkan/pvr_query.c.orig
+++ src/imagination/vulkan/pvr_query.c
@@ -51,6 +51,7 @@
 static uint32_t pvr_reports_per_query(const struct pvr_query_pool *pool)
 {
    switch (pool->query_type) {
+   case VK_QUERY_TYPE_TIMESTAMP:
    case VK_QUERY_TYPE_OCCLUSION:
       return 1u;
 
@@ -122,6 +123,8 @@
     * query.
     * We don't currently support timestamp queries.
     * VkQueueFamilyProperties->timestampValidBits = 0.
+    * An application may still create a timestamp pool.  It gets the storage of
+    * an occlusion pool and no command writes it.
     * We don't currently support pipeline statistics queries.
     * VkPhysicalDeviceFeatures->pipelineStatisticsQuery = false.
     */
@@ -130,6 +133,7 @@
    pool->query_report_count = pvr_reports_per_query(pool);
 
    switch (pool->query_type) {
+   case VK_QUERY_TYPE_TIMESTAMP:
    case VK_QUERY_TYPE_OCCLUSION:
       return pvr_occlusion_query_pool_setup(device, pool);
 
@@ -159,6 +163,7 @@
       return;
 
    switch (pool->query_type) {
+   case VK_QUERY_TYPE_TIMESTAMP:
    case VK_QUERY_TYPE_OCCLUSION:
       pvr_occlusion_query_pool_cleanup(pool);
       break;
@@ -382,6 +387,7 @@
       }
 
       switch (pool->query_type) {
+      case VK_QUERY_TYPE_TIMESTAMP:
       case VK_QUERY_TYPE_OCCLUSION:
          pvr_occlusion_query_pool_get_result(device, pool, query_idx, &count);
          break;
