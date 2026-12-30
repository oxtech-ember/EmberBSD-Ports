--- src/thinsrv/headless/headless.cpp
+++ src/thinsrv/headless/headless.cpp
@@ -31,8 +31,8 @@
 {
 	printf("drawpile-srv %s\n", cmake_config::version());
 	printf(
-		"Protocol version: %d.%d\n", cmake_config::proto::major(),
-		cmake_config::proto::minor());
+		"Protocol version: %d.%d\n", cmake_config::proto::protocolMajor(),
+		cmake_config::proto::protocolMinor());
 	printf(
 		"Qt version: %s (compiled against %s)\n", qVersion(), QT_VERSION_STR);
 	printf(
