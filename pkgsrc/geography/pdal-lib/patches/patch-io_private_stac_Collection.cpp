$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- io/private/stac/Collection.cpp.orig
+++ io/private/stac/Collection.cpp
@@ -35,7 +35,7 @@
 
 #include "Utils.hpp"
 #include <nlohmann/json.hpp>
-#include <schema-validator/json-schema.hpp>
+#include <nlohmann/json-schema.hpp>
 
 namespace pdal
 {
