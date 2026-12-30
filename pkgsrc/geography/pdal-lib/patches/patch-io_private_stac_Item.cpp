$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- io/private/stac/Item.cpp.orig
+++ io/private/stac/Item.cpp
@@ -35,7 +35,7 @@
 #include "Item.hpp"
 
 #include <nlohmann/json.hpp>
-#include <schema-validator/json-schema.hpp>
+#include <nlohmann/json-schema.hpp>
 
 #include <pdal/util/private/JsonSupport.hpp>
 
