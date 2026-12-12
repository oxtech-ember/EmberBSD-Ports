$NetBSD$

Hide the PCB_LAYER_ID_COUNT sentinel from magic_enum reflection.
magic_enum 0.10 rejects named enumerators outside its default range
[-128, 127]; PCB_LAYER_ID_COUNT is 128. magic_enum 0.9 silently left it
out, so hiding it keeps the reflected PCB_LAYER_ID values unchanged.

--- include/layer_ids.h.orig
+++ include/layer_ids.h
@@ -935,4 +935,20 @@
 
 KICOMMON_API PCB_LAYER_ID ToLAYER_ID( int aLayer );
 
+// magic_enum 0.10 rejects a named enumerator outside its default reflection
+// range [-128, 127]. PCB_LAYER_ID_COUNT (128) is the layer count, not a layer;
+// magic_enum 0.9 silently left it out of reflection. Hide it explicitly so the
+// reflected PCB_LAYER_ID values stay the same as with magic_enum 0.9.
+#include <magic_enum.hpp>
+
+template <>
+constexpr magic_enum::customize::customize_t
+magic_enum::customize::enum_name<PCB_LAYER_ID>( PCB_LAYER_ID aValue ) noexcept
+{
+    if( aValue == PCB_LAYER_ID_COUNT )
+        return magic_enum::customize::invalid_tag;
+
+    return magic_enum::customize::default_tag;
+}
+
 #endif // LAYER_IDS_H
