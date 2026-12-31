$NetBSD$

Convert the GVariant type name to QString before storing it with Qt 6.

--- pv/globalsettings.cpp.orig
+++ pv/globalsettings.cpp
@@ -324,7 +324,7 @@
 		g_variant_get_size(v));
 
 	settings.setValue("value", var_data);
-	settings.setValue("type", var_type_str);
+	settings.setValue("type", QString::fromLatin1(var_type_str));
 
 	g_free(var_type_str);
 }
