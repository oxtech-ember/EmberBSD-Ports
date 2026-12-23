$NetBSD$

Use the public pthread condition attributes on NetBSD 11.1 and 11.2.
Keep the header macros unchanged for consumers.
Origin: EmberBSD (AI-assisted).

--- boost/interprocess/sync/posix/condition.hpp.orig
+++ boost/interprocess/sync/posix/condition.hpp
@@ -151,4 +151,10 @@
 {
    int res;
+#if defined(__NetBSD__)
+# pragma push_macro("pthread_condattr_init")
+# undef pthread_condattr_init
+# pragma push_macro("pthread_condattr_destroy")
+# undef pthread_condattr_destroy
+#endif
    pthread_condattr_t cond_attr;
    res = pthread_condattr_init(&cond_attr);
@@ -163,4 +169,8 @@
    res = pthread_cond_init(&m_condition, &cond_attr);
    pthread_condattr_destroy(&cond_attr);
+#if defined(__NetBSD__)
+# pragma pop_macro("pthread_condattr_destroy")
+# pragma pop_macro("pthread_condattr_init")
+#endif
    if(res != 0){
       throw interprocess_exception(res);
