$NetBSD$

Include the declaration of std::from_chars directly.
Origin: EmberBSD (AI-assisted).

--- source/blender/editors/asset/intern/asset_indexer_remote_listing_v1.cc.orig
+++ source/blender/editors/asset/intern/asset_indexer_remote_listing_v1.cc
@@ -6,4 +6,6 @@
  * \ingroup edasset
  */
+
+#include <charconv>

 #include <fmt/format.h>
