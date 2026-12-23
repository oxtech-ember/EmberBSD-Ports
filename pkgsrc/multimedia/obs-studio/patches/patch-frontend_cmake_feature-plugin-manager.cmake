$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- frontend/cmake/feature-plugin-manager.cmake.orig
+++ frontend/cmake/feature-plugin-manager.cmake
@@ -31,5 +31,5 @@
   configure_file(plugin-manager/LoaderPaths_Linux.hpp.in LoaderPaths_Linux.hpp @ONLY)
   target_sources(obs-studio PRIVATE plugin-manager/PluginModuleLoader_Linux.cpp LoaderPaths_Linux.hpp)
-elseif(OS_FREEBSD OR OS_OPENBSD)
+elseif(OS_FREEBSD OR OS_OPENBSD OR OS_NETBSD)
   configure_file(plugin-manager/LoaderPaths_BSD.hpp.in LoaderPaths_BSD.hpp @ONLY)
   target_sources(obs-studio PRIVATE plugin-manager/PluginModuleLoader_BSD.cpp LoaderPaths_BSD.hpp)
