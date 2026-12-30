--- src/drawdance/libcommon/dpcommon/common.h.orig
+++ src/drawdance/libcommon/dpcommon/common.h
@@ -46,6 +46,8 @@
 #        define DP_PLATFORM "darwin"
 #    elif defined(__linux__)
 #        define DP_PLATFORM "linux"
+#    elif defined(__NetBSD__)
+#        define DP_PLATFORM "netbsd"
 #    elif defined(__HAIKU__)
 #        define DP_PLATFORM "haiku"
 #    else
