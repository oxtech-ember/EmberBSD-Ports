$NetBSD$

Only the FreeBSD frontend needs libprocstat.

--- frontend/cmake/os-freebsd.cmake.orig
+++ frontend/cmake/os-freebsd.cmake
@@ -8,5 +8,5 @@
 )
 target_compile_definitions(obs-studio PRIVATE OBS_INSTALL_PREFIX="${OBS_INSTALL_PREFIX}")
-target_link_libraries(obs-studio PRIVATE Qt::DBus procstat)
+target_link_libraries(obs-studio PRIVATE Qt::DBus $<$<NOT:$<BOOL:${OS_NETBSD}>>:procstat>)

 find_package(Libpci REQUIRED)
