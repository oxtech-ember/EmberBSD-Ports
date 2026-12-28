$NetBSD$

Use the installed libwebem API instead of vendored headers.
Origin: EmberBSD contributors (AI-assisted).

--- hardware/ASyncWebsocket.cpp.orig
+++ hardware/ASyncWebsocket.cpp
@@ -1,8 +1,8 @@
 #include "stdafx.h"
 #include "ASyncWebsocket.h"
 #include "../main/Logger.h"
-#include "../extern/libwebem/src/sha1.h"
-#include "../extern/libwebem/include/libwebem/Base64.h"
+#include <openssl/sha.h>
+#include <libwebem/Base64.h>
 #include <random>
 #include <sstream>
 #include <algorithm>
@@ -51,7 +51,7 @@
     const std::string magic = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
     std::string combined = key + magic;
     uint8_t hash[20]{};
-    sha1::calc(combined.data(), static_cast<int>(combined.size()), hash);
+    SHA1(reinterpret_cast<const unsigned char*>(combined.data()), combined.size(), hash);
     return base64_encode_buf(hash, 20);
 }
 
