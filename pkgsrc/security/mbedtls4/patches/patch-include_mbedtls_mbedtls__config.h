$NetBSD$

Provide the Thread commissioning API for OpenThread.
Origin: EmberBSD contributors (AI-assisted).

--- include/mbedtls/mbedtls_config.h.orig
+++ include/mbedtls/mbedtls_config.h
@@ -288,7 +288,7 @@
  * enabled as well):
  *      MBEDTLS_TLS_ECJPAKE_WITH_AES_128_CCM_8
  */
-//#define MBEDTLS_KEY_EXCHANGE_ECJPAKE_ENABLED
+#define MBEDTLS_KEY_EXCHANGE_ECJPAKE_ENABLED
 
 /**
  * \def MBEDTLS_KEY_EXCHANGE_PSK_ENABLED
