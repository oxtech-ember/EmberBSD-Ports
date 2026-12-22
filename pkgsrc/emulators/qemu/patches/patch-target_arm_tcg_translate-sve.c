$NetBSD: patch-target_arm_tcg_translate-sve.c,v 1.4 2026/04/27 10:25:01 adam Exp $

Avoid the FSCALE macro conflict on SunOS.

--- target/arm/tcg/translate-sve.c.orig
+++ target/arm/tcg/translate-sve.c
@@ -4513,6 +4513,9 @@
     gen_helper_sve_fscalbn_s,
     gen_helper_sve_fscalbn_d,
 };
+#ifdef FSCALE
+#undef FSCALE
+#endif
 TRANS_FEAT(FSCALE, aa64_sme_or_sve, gen_gvec_fpst_arg_zpzz,
            sve_fscalbn_zpzz_fns[a->esz], a)
 TRANS_FEAT(BFSCALE, aa64_sve_bfscale, gen_gvec_fpst_arg_zpzz,
