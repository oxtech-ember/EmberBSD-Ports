Expose the same callback ABI to the library and its consumers.

--- isotp_config.h.orig
+++ isotp_config.h
@@ -15,1 +15,4 @@
 #define ISOTPC_CONFIG_H
+
+#define ISO_TP_USER_SEND_CAN_ARG 1
+#define ISO_TP_NO_FORMATTED_ERRORS 1
