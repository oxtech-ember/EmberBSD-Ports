$NetBSD$

Construct the ELF shared library name on NetBSD.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- src/shared_library.c.orig
+++ src/shared_library.c
@@ -303,7 +303,7 @@
   // through with written == 0 ("failed to format library name"), regardless
   // of which backend RCL_LOGGING_IMPLEMENTATION selects. wasm32 side modules
   // use the same "lib<name>.so" naming convention as Linux.
-#if defined(__linux__) || defined(__QNXNTO__) || defined(__EMSCRIPTEN__)
+#if defined(__linux__) || defined(__NetBSD__) || defined(__QNXNTO__) || defined(__EMSCRIPTEN__)
   if (debug) {
     if (buffer_size >= (strlen(library_name) + 8)) {
       written = rcutils_snprintf(
