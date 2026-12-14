$NetBSD$

Origin: EmberBSD (AI-assisted), local, not submitted upstream.
Use the verified archive tag and the timestamp of an unmodified source file.
Use the upstream parser and generate the same version header as a Git build.

--- cmake/modules/Git.cmake.orig
+++ cmake/modules/Git.cmake
@@ -6,4 +6,17 @@
 include_guard(GLOBAL)

+# Release archives do not contain the Git metadata used by git describe.
+if(DEFINED QGC_ARCHIVE_TAG)
+    if(NOT QGC_ARCHIVE_TAG MATCHES "^v[0-9]+[.][0-9]+[.][0-9]+$")
+        message(FATAL_ERROR "Invalid release tag: ${QGC_ARCHIVE_TAG}")
+    endif()
+    set(QGC_GIT_BRANCH "unknown")
+    set(QGC_GIT_HASH "unknown")
+    set(QGC_GIT_DIRTY FALSE)
+    set(QGC_APP_VERSION_STR "${QGC_ARCHIVE_TAG}")
+    set(QGC_APP_VERSION "${QGC_ARCHIVE_TAG}")
+    set(QGC_APP_VERSION_DEV "0")
+    file(TIMESTAMP "${CMAKE_SOURCE_DIR}/src/qgc_version.h.in" QGC_APP_DATE "%Y-%m-%dT%H:%M:%S%z" UTC)
+else()
 find_package(Git QUIET)

@@ -144,4 +157,5 @@
 endif()
 # cmake_print_variables(QGC_APP_DATE)
+endif()

 # ----------------------------------------------------------------------------
