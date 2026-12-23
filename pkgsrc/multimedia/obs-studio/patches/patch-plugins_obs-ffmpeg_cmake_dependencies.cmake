$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- plugins/obs-ffmpeg/cmake/dependencies.cmake.orig
+++ plugins/obs-ffmpeg/cmake/dependencies.cmake
@@ -16,5 +16,5 @@
   find_package(AMF 1.4.29 REQUIRED)
   add_subdirectory(obs-amf-test)
-elseif(OS_LINUX OR OS_FREEBSD OR OS_OPENBSD)
+elseif(OS_LINUX OR OS_FREEBSD OR OS_OPENBSD OR OS_NETBSD)
   find_package(Libva REQUIRED)
   find_package(Libpci REQUIRED)
