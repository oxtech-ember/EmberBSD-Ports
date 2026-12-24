$NetBSD$

Use the crypto(4) hardware for TLS when it is present.

--- src/internal.c.orig
+++ src/internal.c
@@ -2916,6 +2916,8 @@
     ctx->devId = WOLFSSL_CAAM_DEVID;
 #elif defined(HAVE_ARIA) && defined(WOLF_CRYPTO_CB)
     ctx->devId = WOLFSSL_ARIA_DEVID;
+#elif defined(WOLFSSL_NETBSD_CRYPTODEV) && defined(WOLF_CRYPTO_CB)
+    ctx->devId = wc_CryptoCb_DefaultDevID();
 #else
     ctx->devId = INVALID_DEVID;
 #endif
