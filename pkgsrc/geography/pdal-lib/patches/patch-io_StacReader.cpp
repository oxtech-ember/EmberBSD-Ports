$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- io/StacReader.cpp.orig
+++ io/StacReader.cpp
@@ -43,7 +43,7 @@
 
 #include <arbiter/arbiter.hpp>
 #include <nlohmann/json.hpp>
-#include <schema-validator/json-schema.hpp>
+#include <nlohmann/json-schema.hpp>
 
 #include <pdal/util/ThreadPool.hpp>
 #include <pdal/util/ProgramArgs.hpp>
