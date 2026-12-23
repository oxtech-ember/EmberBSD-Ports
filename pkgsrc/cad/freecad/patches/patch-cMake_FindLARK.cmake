$NetBSD$

--- cMake/FindLARK.cmake.orig
+++ cMake/FindLARK.cmake
@@ -13,15 +13,32 @@
 if(Python3_EXECUTABLE)
     message(STATUS "FindLark: Using Python3_EXECUTABLE = ${Python3_EXECUTABLE}")

-    # try to import lark into Python interpreter
-    execute_process(
-        COMMAND "${Python3_EXECUTABLE}" "-c"
-        "import lark; print(lark.__version__)"
-        RESULT_VARIABLE _LARK_SEARCH_SUCCESS
-        OUTPUT_VARIABLE LARK_VERSION
-        ERROR_VARIABLE _LARK_ERROR_VALUE
-        OUTPUT_STRIP_TRAILING_WHITESPACE
-    )
+    if(CMAKE_CROSSCOMPILING AND FREECAD_TARGET_PYTHON_SITE_PACKAGES)
+        find_file(_LARK_INIT_FILE NAMES __init__.py
+            PATHS "${FREECAD_TARGET_PYTHON_SITE_PACKAGES}/lark" NO_DEFAULT_PATH)
+        file(GLOB _LARK_METADATA
+            "${FREECAD_TARGET_PYTHON_SITE_PACKAGES}/lark-*.dist-info/METADATA")
+        if(_LARK_INIT_FILE AND _LARK_METADATA)
+            list(GET _LARK_METADATA 0 _LARK_METADATA_FILE)
+            file(STRINGS "${_LARK_METADATA_FILE}" _LARK_VERSION_LINE
+                REGEX "^Version: ")
+            string(REGEX REPLACE "^Version: " "" LARK_VERSION
+                "${_LARK_VERSION_LINE}")
+            set(_LARK_SEARCH_SUCCESS 0)
+        else()
+            set(_LARK_SEARCH_SUCCESS 1)
+            set(_LARK_ERROR_VALUE "Target Lark package metadata is missing")
+        endif()
+    else()
+        execute_process(
+            COMMAND "${Python3_EXECUTABLE}" "-c"
+            "import lark; print(lark.__version__)"
+            RESULT_VARIABLE _LARK_SEARCH_SUCCESS
+            OUTPUT_VARIABLE LARK_VERSION
+            ERROR_VARIABLE _LARK_ERROR_VALUE
+            OUTPUT_STRIP_TRAILING_WHITESPACE
+        )
+    endif()

     message(DEBUG "FindLark: Result = ${_LARK_SEARCH_SUCCESS}")
     message(DEBUG "FindLark: Version = ${LARK_VERSION}")
