$NetBSD$

Use getprogname on NetBSD.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- src/process.c.orig
+++ src/process.c
@@ -60,7 +60,7 @@
   RCUTILS_CHECK_ALLOCATOR_WITH_MSG(
     &allocator, "invalid allocator", return NULL);
 
-#if defined __APPLE__ || defined __FreeBSD__ || (defined __ANDROID__ && __ANDROID_API__ >= 21)
+#if defined __APPLE__ || defined __FreeBSD__ || defined __NetBSD__ || (defined __ANDROID__ && __ANDROID_API__ >= 21)
   const char * appname = getprogname();
 #elif (defined __GNUC__ && !defined(__MINGW64__)) && !defined(__QNXNTO__) && !defined(__OHOS__)
   const char * appname = program_invocation_name;
@@ -87,7 +87,7 @@
   }
 
   // Get just the executable name (Unix may return the absolute path)
-#if defined __APPLE__ || defined __FreeBSD__ || (defined __GNUC__ && !defined(__MINGW64__))
+#if defined __APPLE__ || defined __FreeBSD__ || defined __NetBSD__ || (defined __GNUC__ && !defined(__MINGW64__))
   // We need an intermediate copy because basename may modify its arguments
   char * intermediate = rcutils_strdup(appname, allocator);
   if (NULL == intermediate) {
