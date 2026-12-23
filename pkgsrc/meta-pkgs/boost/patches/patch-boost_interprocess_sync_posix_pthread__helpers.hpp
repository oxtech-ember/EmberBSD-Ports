$NetBSD$

Use the public pthread condition attributes on NetBSD 11.1 and 11.2.
Keep the header macros unchanged for consumers.
Origin: EmberBSD (AI-assisted).

--- boost/interprocess/sync/posix/pthread_helpers.hpp.orig
+++ boost/interprocess/sync/posix/pthread_helpers.hpp
@@ -60,4 +60,10 @@

    //!Makes pthread_condattr_t cleanup easy when using exceptions
+#if defined(__NetBSD__)
+# pragma push_macro("pthread_condattr_init")
+# undef pthread_condattr_init
+# pragma push_macro("pthread_condattr_destroy")
+# undef pthread_condattr_destroy
+#endif
    struct condattr_wrapper
    {
@@ -72,4 +78,8 @@
       //!Destructor
      ~condattr_wrapper() { pthread_condattr_destroy(&m_attr); }
+#if defined(__NetBSD__)
+# pragma pop_macro("pthread_condattr_destroy")
+# pragma pop_macro("pthread_condattr_init")
+#endif

       //!This allows using condattr_wrapper as pthread_condattr_t
