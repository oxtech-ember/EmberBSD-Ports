$NetBSD$

Let the hardware behind crypto(4) do the AES work of AES-GCM.

--- wolfcrypt/src/cryptocb.c.orig
+++ wolfcrypt/src/cryptocb.c
@@ -506,12 +506,187 @@
     dev->ctx   = NULL;
 }
 
+
+#if defined(WOLFSSL_NETBSD_CRYPTODEV) && defined(HAVE_AESGCM)
+
+/*
+ * AES-GCM with the AES hardware behind crypto(4) of NetBSD.
+ *
+ * crypto(4) takes no additional data for AES-GCM, so only the counter mode goes
+ * there, and GHASH stays here.  CRYPTO_AES_CTR is that of RFC 3686: the first
+ * four bytes of the nonce belong to the key, and the counter starts at one.
+ * This is the counter block of GCM for the tag, and the data follow it.
+ * Without the hardware or for other parameters, the software does the work.
+ */
+#include <sys/ioctl.h>
+#include <crypto/cryptodev.h>
+#include <fcntl.h>
+#include <unistd.h>
+
+#define NETBSD_CRYPTO_DEVID  0x4e42
+
+typedef struct NetbsdSession {
+    word32 ses;
+    word32 keySz;       /* with the nonce */
+    byte   key[AES_256_KEY_SIZE + 4];
+} NetbsdSession;
+
+static int netbsdCryptoFd = -1;
+
+static void NetbsdCloseSession(Aes* aes)
+{
+    NetbsdSession* session = (NetbsdSession*)aes->devCtx;
+
+    if (session != NULL) {
+        u_int32_t ses = session->ses;
+
+        (void)ioctl(netbsdCryptoFd, CIOCFSESSION, &ses);
+        wc_ForceZero(session, sizeof(*session));
+        XFREE(session, aes->heap, DYNAMIC_TYPE_AES);
+        aes->devCtx = NULL;
+    }
+}
+
+/* TLS can give a new key to the same object, so compare it each time. */
+static NetbsdSession* NetbsdOpenSession(Aes* aes, const byte* nonce)
+{
+    NetbsdSession* session = (NetbsdSession*)aes->devCtx;
+    struct session_op op;
+    const word32 keySz = (word32)aes->keylen;
+
+    if (session != NULL && session->keySz == keySz + 4 &&
+            XMEMCMP(session->key, aes->devKey, keySz) == 0 &&
+            XMEMCMP(session->key + keySz, nonce, 4) == 0) {
+        return session;
+    }
+    NetbsdCloseSession(aes);
+    session = (NetbsdSession*)XMALLOC(sizeof(*session), aes->heap,
+        DYNAMIC_TYPE_AES);
+    if (session == NULL)
+        return NULL;
+    session->keySz = keySz + 4;
+    XMEMCPY(session->key, aes->devKey, keySz);
+    XMEMCPY(session->key + keySz, nonce, 4);
+    XMEMSET(&op, 0, sizeof(op));
+    op.cipher = CRYPTO_AES_CTR;
+    op.keylen = session->keySz;
+    op.key = session->key;
+    if (ioctl(netbsdCryptoFd, CIOCGSESSION, &op) == -1) {
+        wc_ForceZero(session, sizeof(*session));
+        XFREE(session, aes->heap, DYNAMIC_TYPE_AES);
+        return NULL;
+    }
+    session->ses = op.ses;
+    aes->devCtx = session;
+    return session;
+}
+
+static int NetbsdAesGcm(Aes* aes, int enc, byte* out, const byte* in,
+    word32 sz, const byte* iv, word32 ivSz, byte* tag, word32 tagSz,
+    const byte* authIn, word32 authInSz)
+{
+    NetbsdSession* session;
+    struct crypt_op op;
+    byte hash[WC_AES_BLOCK_SIZE];
+    byte* buf;
+    word32 i, bufSz;
+    int ret = 0;
+
+    if (ivSz != GCM_NONCE_MID_SZ || sz > 0xf000 || tagSz > sizeof(hash) ||
+            (aes->keylen != AES_128_KEY_SIZE && aes->keylen != AES_256_KEY_SIZE))
+        return CRYPTOCB_UNAVAILABLE;
+    session = NetbsdOpenSession(aes, iv);
+    if (session == NULL)
+        return CRYPTOCB_UNAVAILABLE;
+    /* The first block gives the mask of the tag. */
+    bufSz = WC_AES_BLOCK_SIZE + ((sz + WC_AES_BLOCK_SIZE - 1) &
+        ~(word32)(WC_AES_BLOCK_SIZE - 1));
+    buf = (byte*)XMALLOC(bufSz, aes->heap, DYNAMIC_TYPE_TMP_BUFFER);
+    if (buf == NULL)
+        return CRYPTOCB_UNAVAILABLE;
+    XMEMSET(buf, 0, WC_AES_BLOCK_SIZE);
+    if (sz != 0)
+        XMEMCPY(buf + WC_AES_BLOCK_SIZE, in, sz);
+    XMEMSET(buf + WC_AES_BLOCK_SIZE + sz, 0, bufSz - WC_AES_BLOCK_SIZE - sz);
+    if (!enc)
+        GHASH(&aes->gcm, authIn, authInSz, in, sz, hash, sizeof(hash));
+
+    XMEMSET(&op, 0, sizeof(op));
+    op.ses = session->ses;
+    op.op = COP_ENCRYPT;
+    op.len = bufSz;
+    op.src = op.dst = buf;
+    op.iv = (byte*)(wc_ptr_t)iv + 4;
+    if (ioctl(netbsdCryptoFd, CIOCCRYPT, &op) == -1) {
+        ret = CRYPTOCB_UNAVAILABLE;
+    }
+    else if (enc) {
+        if (sz != 0)
+            XMEMCPY(out, buf + WC_AES_BLOCK_SIZE, sz);
+        GHASH(&aes->gcm, authIn, authInSz, out, sz, hash, sizeof(hash));
+        for (i = 0; i < tagSz; i++)
+            tag[i] = hash[i] ^ buf[i];
+    }
+    else {
+        for (i = 0; i < tagSz; i++)
+            hash[i] ^= buf[i];
+        if (wc_ConstantCompare(hash, tag, (int)tagSz) != 0)
+            ret = AES_GCM_AUTH_E;
+        else if (sz != 0)
+            XMEMCPY(out, buf + WC_AES_BLOCK_SIZE, sz);
+    }
+    wc_ForceZero(buf, bufSz);
+    XFREE(buf, aes->heap, DYNAMIC_TYPE_TMP_BUFFER);
+    return ret;
+}
+
+static int NetbsdCryptoCb(int devId, wc_CryptoInfo* info, void* ctx)
+{
+    (void)devId;
+    (void)ctx;
+    if (info->algo_type == WC_ALGO_TYPE_FREE &&
+            info->free.algo == WC_ALGO_TYPE_CIPHER &&
+            info->free.type == WC_CIPHER_AES) {
+        NetbsdCloseSession((Aes*)info->free.obj);
+    }
+    else if (info->algo_type == WC_ALGO_TYPE_CIPHER &&
+            info->cipher.type == WC_CIPHER_AES_GCM) {
+        if (info->cipher.enc) {
+            wc_CryptoCb_AesAuthEnc* a = &info->cipher.aesgcm_enc;
+
+            return NetbsdAesGcm(a->aes, 1, a->out, a->in, a->sz, a->iv,
+                a->ivSz, a->authTag, a->authTagSz, a->authIn, a->authInSz);
+        }
+        else {
+            wc_CryptoCb_AesAuthDec* a = &info->cipher.aesgcm_dec;
+
+            return NetbsdAesGcm(a->aes, 0, a->out, a->in, a->sz, a->iv,
+                a->ivSz, (byte*)(wc_ptr_t)a->authTag, a->authTagSz, a->authIn,
+                a->authInSz);
+        }
+    }
+    return CRYPTOCB_UNAVAILABLE;
+}
+
+static void NetbsdCryptoInit(void)
+{
+    if (netbsdCryptoFd == -1)
+        netbsdCryptoFd = open("/dev/crypto", O_RDWR | O_CLOEXEC);
+    if (netbsdCryptoFd != -1)
+        (void)wc_CryptoCb_RegisterDevice(NETBSD_CRYPTO_DEVID, NetbsdCryptoCb,
+            NULL);
+}
+#endif /* WOLFSSL_NETBSD_CRYPTODEV && HAVE_AESGCM */
+
 void wc_CryptoCb_Init(void)
 {
     int i;
     for (i = 0; i < MAX_CRYPTO_DEVID_CALLBACKS; i++) {
         wc_CryptoCb_ClearDev(&gCryptoDev[i]);
     }
+#if defined(WOLFSSL_NETBSD_CRYPTODEV) && defined(HAVE_AESGCM)
+    NetbsdCryptoInit();
+#endif
 }
 
 void wc_CryptoCb_Cleanup(void)
