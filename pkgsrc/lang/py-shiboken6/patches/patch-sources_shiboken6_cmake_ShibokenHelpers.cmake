$NetBSD$

Use the host generator run paths on Darwin. Library path overrides
can redirect system libraries to incompatible SDK libraries.

--- sources/shiboken6/cmake/ShibokenHelpers.cmake.orig
+++ sources/shiboken6/cmake/ShibokenHelpers.cmake
@@ -757,9 +757,7 @@
 %*")
     elseif(CMAKE_HOST_APPLE)
-        string(REPLACE ";" ":" path_dirs_native "${path_dirs_native}")
-        file(WRITE "${wrapper_path}" "#!/bin/bash
-export DYLD_LIBRARY_PATH=${path_dirs_native}:$DYLD_LIBRARY_PATH
-export DYLD_FRAMEWORK_PATH=${path_dirs_native}:$DYLD_FRAMEWORK_PATH
-$@")
+        file(WRITE "${wrapper_path}" [=[#!/bin/sh
+exec "$@"
+]=])
     else()
         string(REPLACE ";" ":" path_dirs_native "${path_dirs_native}")
