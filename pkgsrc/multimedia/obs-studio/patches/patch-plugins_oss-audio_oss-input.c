$NetBSD$

Use native NetBSD audio devices and the available OSS sample formats.
Origin: EmberBSD (AI-assisted).

--- plugins/oss-audio/oss-input.c.orig
+++ plugins/oss-audio/oss-input.c
@@ -35,5 +35,9 @@
 #define OSS_MAX_CHANNELS 8

+#ifdef __NetBSD__
+#define OSS_DSP_DEFAULT "/dev/audio"
+#else
 #define OSS_DSP_DEFAULT "/dev/dsp"
+#endif
 #define OSS_SNDSTAT_PATH "/dev/sndstat"
 #define OSS_RATE_DEFAULT 48000
@@ -93,10 +97,18 @@
 	case AFMT_S32_LE:
 	case AFMT_S32_BE:
+#ifdef AFMT_U32_LE
 	case AFMT_U32_LE:
+#endif
+#ifdef AFMT_U32_BE
 	case AFMT_U32_BE:
+#endif
 	case AFMT_S24_LE:
 	case AFMT_S24_BE:
+#ifdef AFMT_U24_LE
 	case AFMT_U24_LE:
+#endif
+#ifdef AFMT_U24_BE
 	case AFMT_U24_BE:
+#endif
 		return 32;
 	}
@@ -540,4 +552,6 @@

 	fclose(fp);
+#else
+	(void)p;
 #endif /* defined(__FreeBSD__) || defined(__DragonFly__) */
 }
