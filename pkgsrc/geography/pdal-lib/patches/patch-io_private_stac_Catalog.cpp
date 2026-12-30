$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- io/private/stac/Catalog.cpp.orig
+++ io/private/stac/Catalog.cpp
@@ -36,7 +36,7 @@
 #include "Collection.hpp"
 
 #include <nlohmann/json.hpp>
-#include <schema-validator/json-schema.hpp>
+#include <nlohmann/json-schema.hpp>
 
 namespace pdal
 {
