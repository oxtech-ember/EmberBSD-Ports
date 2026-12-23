$NetBSD$

Use the public libpthread symbols on NetBSD 11.1 and 11.2.
Restore the header macros before returning to consumer code.
Origin: EmberBSD (AI-assisted).

--- include/asio/detail/impl/posix_event.ipp.orig
+++ include/asio/detail/impl/posix_event.ipp
@@ -38,4 +38,12 @@
 #else // (defined(__MACH__) && defined(__APPLE__))
       // || (defined(__ANDROID__) && (__ANDROID_API__ < 21))
+#if defined(__NetBSD__)
+# pragma push_macro("pthread_condattr_init")
+# undef pthread_condattr_init
+# pragma push_macro("pthread_condattr_setclock")
+# undef pthread_condattr_setclock
+# pragma push_macro("pthread_condattr_destroy")
+# undef pthread_condattr_destroy
+#endif
   ::pthread_condattr_t attr;
   int error = ::pthread_condattr_init(&attr);
@@ -47,4 +55,9 @@
     ::pthread_condattr_destroy(&attr);
   }
+#if defined(__NetBSD__)
+# pragma pop_macro("pthread_condattr_destroy")
+# pragma pop_macro("pthread_condattr_setclock")
+# pragma pop_macro("pthread_condattr_init")
+#endif
 #endif // (defined(__MACH__) && defined(__APPLE__))
        // || (defined(__ANDROID__) && (__ANDROID_API__ < 21))
