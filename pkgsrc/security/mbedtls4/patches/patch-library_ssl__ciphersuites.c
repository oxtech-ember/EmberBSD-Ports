$NetBSD$

Keep the system default suite list unchanged for other consumers.
Origin: EmberBSD contributors (AI-assisted).

--- library/ssl_ciphersuites.c.orig
+++ library/ssl_ciphersuites.c
@@ -106,8 +106,7 @@
     MBEDTLS_TLS_ECDHE_PSK_WITH_CAMELLIA_128_CBC_SHA256,
     MBEDTLS_TLS_ECDHE_PSK_WITH_ARIA_128_CBC_SHA256,
 
-    /* The ECJPAKE suite */
-    MBEDTLS_TLS_ECJPAKE_WITH_AES_128_CCM_8,
+    /* Thread applications select ECJPAKE explicitly. */
 
     /* The PSK suites */
     MBEDTLS_TLS_PSK_WITH_CHACHA20_POLY1305_SHA256,
