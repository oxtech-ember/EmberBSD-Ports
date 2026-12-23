$NetBSD$

--- cMake/FindPySide6.cmake.orig
+++ cMake/FindPySide6.cmake
@@ -46,27 +46,36 @@
     endif()

     if(BUILD_GUI AND _pyside6_qtsvgwidgets_consumers)
-        execute_process(
-            COMMAND ${Python3_EXECUTABLE} -c "import PySide6.QtSvgWidgets"
-            RESULT_VARIABLE PYSIDE6_QTSVGWIDGETS_IMPORT_FAILED
-            ERROR_VARIABLE PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR
-            OUTPUT_QUIET
-        )
+        if(CMAKE_CROSSCOMPILING)
+            file(GLOB PYSIDE6_QTSVGWIDGETS_MODULE
+                "${PYSIDE_PYTHONPATH}/QtSvgWidgets*.so")
+            if(NOT PYSIDE6_QTSVGWIDGETS_MODULE)
+                message(FATAL_ERROR
+                    "PySide6.QtSvgWidgets target module is missing from ${PYSIDE_PYTHONPATH}")
+            endif()
+        else()
+            execute_process(
+                COMMAND ${Python3_EXECUTABLE} -c "import PySide6.QtSvgWidgets"
+                RESULT_VARIABLE PYSIDE6_QTSVGWIDGETS_IMPORT_FAILED
+                ERROR_VARIABLE PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR
+                OUTPUT_QUIET
+            )

-        if(PYSIDE6_QTSVGWIDGETS_IMPORT_FAILED)
-            list(JOIN _pyside6_qtsvgwidgets_consumers ", " _pyside6_qtsvgwidgets_consumer_list)
-            string(STRIP "${PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR}" PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR)
-            message(FATAL_ERROR
-" --------------------------------------------------------
- PySide6.QtSvgWidgets Python module not found.
- This configuration enables modules that require it: ${_pyside6_qtsvgwidgets_consumer_list}
- BIM and Material use it for SVG previews.
- Install python3-pyside6.qtsvgwidgets or provide a PySide6 installation
- that includes QtSvgWidgets.
- Python executable: ${Python3_EXECUTABLE}
- Import error: ${PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR}
- --------------------------------------------------------"
-            )
+            if(PYSIDE6_QTSVGWIDGETS_IMPORT_FAILED)
+                list(JOIN _pyside6_qtsvgwidgets_consumers ", " _pyside6_qtsvgwidgets_consumer_list)
+                string(STRIP "${PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR}" PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR)
+                message(FATAL_ERROR
+    " --------------------------------------------------------
+     PySide6.QtSvgWidgets Python module not found.
+     This configuration enables modules that require it: ${_pyside6_qtsvgwidgets_consumer_list}
+     BIM and Material use it for SVG previews.
+     Install python3-pyside6.qtsvgwidgets or provide a PySide6 installation
+     that includes QtSvgWidgets.
+     Python executable: ${Python3_EXECUTABLE}
+     Import error: ${PYSIDE6_QTSVGWIDGETS_IMPORT_ERROR}
+     --------------------------------------------------------"
+                )
+                endif()
         endif()
     endif()

