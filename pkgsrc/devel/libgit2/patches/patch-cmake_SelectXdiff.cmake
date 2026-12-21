$NetBSD$

Build with the common Git xdiff source and libgit2 adapter.

--- cmake/SelectXdiff.cmake.orig
+++ cmake/SelectXdiff.cmake
@@ -1,16 +1,9 @@
-# Optional external dependency: xdiff
+# Build against the prepared, shared Git xdiff source.
+if(NOT XDIFF_SOURCE_DIR OR NOT EXISTS "${XDIFF_SOURCE_DIR}/xdiff.h")
+    message(FATAL_ERROR "the shared Git xdiff source is required")
+endif()
 
-include(SanitizeInput)
-
-sanitizeinput(USE_XDIFF)
-
-if(USE_XDIFF STREQUAL "system")
-	message(FATAL_ERROR "external/system xdiff is not yet supported")
-elseif(USE_XDIFF STREQUAL "builtin" OR USE_XDIFF STREQUAL "")
-	add_subdirectory("${PROJECT_SOURCE_DIR}/deps/xdiff" "${PROJECT_BINARY_DIR}/deps/xdiff")
-	list(APPEND LIBGIT2_DEPENDENCY_INCLUDES "${PROJECT_SOURCE_DIR}/deps/xdiff")
-	list(APPEND LIBGIT2_DEPENDENCY_OBJECTS "$<TARGET_OBJECTS:xdiff>")
-	add_feature_info("Xdiff" ON "using bundled provider")
-else()
-	message(FATAL_ERROR "asked for unknown Xdiff backend: ${USE_XDIFF}")
-endif()
+add_subdirectory("${PROJECT_SOURCE_DIR}/deps/xdiff" "${PROJECT_BINARY_DIR}/deps/xdiff")
+list(APPEND LIBGIT2_DEPENDENCY_INCLUDES "${XDIFF_SOURCE_DIR}" "${PROJECT_SOURCE_DIR}/deps/xdiff")
+list(APPEND LIBGIT2_DEPENDENCY_OBJECTS "$<TARGET_OBJECTS:xdiff>")
+add_feature_info(Xdiff ON "using the shared Git source")
