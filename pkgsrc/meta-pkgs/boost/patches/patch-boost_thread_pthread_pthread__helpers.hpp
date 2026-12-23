$NetBSD$

Use the public pthread condition attributes on NetBSD 11.1 and 11.2.
Keep the header macros unchanged for consumers.
Origin: EmberBSD (AI-assisted).

--- boost/thread/pthread/pthread_helpers.hpp.orig
+++ boost/thread/pthread/pthread_helpers.hpp
@@ -34,4 +34,12 @@
     {
 #ifdef BOOST_THREAD_INTERNAL_CLOCK_IS_MONO
+#if defined(__NetBSD__)
+# pragma push_macro("pthread_condattr_init")
+# undef pthread_condattr_init
+# pragma push_macro("pthread_condattr_setclock")
+# undef pthread_condattr_setclock
+# pragma push_macro("pthread_condattr_destroy")
+# undef pthread_condattr_destroy
+#endif
       pthread_condattr_t attr;
       int res = pthread_condattr_init(&attr);
@@ -43,4 +51,9 @@
       res = ::pthread_cond_init(c, &attr);
       BOOST_VERIFY(!pthread_condattr_destroy(&attr));
+#if defined(__NetBSD__)
+# pragma pop_macro("pthread_condattr_destroy")
+# pragma pop_macro("pthread_condattr_setclock")
+# pragma pop_macro("pthread_condattr_init")
+#endif
       return res;
 #else
