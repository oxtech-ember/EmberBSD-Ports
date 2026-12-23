$NetBSD$

VMASKMOVPS/PD and VPMASKMOVD/Q loads pass the address to the helper.

--- target/i386/tcg/emit.c.inc.orig
+++ target/i386/tcg/emit.c.inc
@@ -961,9 +961,6 @@ BINARY_INT_SSE(PUNPCKHQDQ, punpckhqdq)
 BINARY_INT_SSE(VPACKUSDW,  packusdw)
 BINARY_INT_SSE(VPERMILPS,  vpermilps)
 BINARY_INT_SSE(VPERMILPD,  vpermilpd)
-BINARY_INT_SSE(VMASKMOVPS, vpmaskmovd)
-BINARY_INT_SSE(VMASKMOVPD, vpmaskmovq)
-
 BINARY_INT_SSE(PMULDQ,    pmuldq)
 
 BINARY_INT_SSE(VAESDEC, aesdec)
@@ -1100,7 +1097,6 @@ static void gen_##uname(DisasContext *s,
 VEXW_AVX(VPSLLV,    vpsllv)
 VEXW_AVX(VPSRLV,    vpsrlv)
 VEXW_AVX(VPSRAV,    vpsrav)
-VEXW_AVX(VPMASKMOV, vpmaskmov)
 
 /* Same as above, but with extra arguments to the helper.  */
 static inline void gen_vsib_avx(DisasContext *s, X86DecodedInsn *decode,
@@ -4739,6 +4735,24 @@ static inline void gen_maskmov(DisasCont
     }
 }
 
+static void gen_VMASKMOVPD(DisasContext *s, X86DecodedInsn *decode)
+{
+    if (!s->vex_l) {
+        gen_helper_vpmaskmovq_xmm(tcg_env, OP_PTR0, OP_PTR1, s->A0);
+    } else {
+        gen_helper_vpmaskmovq_ymm(tcg_env, OP_PTR0, OP_PTR1, s->A0);
+    }
+}
+
+static void gen_VMASKMOVPS(DisasContext *s, X86DecodedInsn *decode)
+{
+    if (!s->vex_l) {
+        gen_helper_vpmaskmovd_xmm(tcg_env, OP_PTR0, OP_PTR1, s->A0);
+    } else {
+        gen_helper_vpmaskmovd_ymm(tcg_env, OP_PTR0, OP_PTR1, s->A0);
+    }
+}
+
 static void gen_VMASKMOVPD_st(DisasContext *s, X86DecodedInsn *decode)
 {
     gen_maskmov(s, decode, gen_helper_vpmaskmovq_st_xmm, gen_helper_vpmaskmovq_st_ymm);
@@ -4934,6 +4948,15 @@ static void gen_VUCOMI(DisasContext *s,
     assume_cc_op(s, CC_OP_EFLAGS);
 }
 
+static void gen_VPMASKMOV(DisasContext *s, X86DecodedInsn *decode)
+{
+    if (s->vex_w) {
+        gen_VMASKMOVPD(s, decode);
+    } else {
+        gen_VMASKMOVPS(s, decode);
+    }
+}
+
 static void gen_VZEROALL(DisasContext *s, X86DecodedInsn *decode)
 {
     TCGv_ptr ptr = tcg_temp_new_ptr();
