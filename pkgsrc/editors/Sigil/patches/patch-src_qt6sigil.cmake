$NetBSD$

Use the target interpreter at runtime. Use Gumbo and Unidecode from Ports.

--- src/qt6sigil.cmake.orig
+++ src/qt6sigil.cmake
@@ -580,7 +580,7 @@
         PROPERTY COMPILE_DEFINITIONS
         SIGIL_SHARE_ROOT="${SIGIL_SHARE_ROOT}" DICTS_ARE_BUNDLED=${INSTALL_BUNDLED_DICTS}
         EXTRA_DICT_DIRS="${EXTRA_DICT_DIRS}" MATHJAX3_DIR="${MATHJAX3_DIR}"
-        DONT_CHECK_UPDATES=${DISABLE_UPDATE_CHECK} VIRT_PYTHON_BIN="${Python3_EXECUTABLE}"
+        DONT_CHECK_UPDATES=${DISABLE_UPDATE_CHECK} VIRT_PYTHON_BIN="${SIGIL_TARGET_PYTHON}"
         _BUNDLED_PYVER="${_BUNDLED_PYVER}" _APPIMAGE_BUILD=${APPIMAGE_BUILD}
     )
 
@@ -627,10 +627,12 @@
         endif()
     endif()
 
-    if( APPIMAGE_BUILD )
-        install( PROGRAMS ${GUMBO_NAME} DESTINATION ${CMAKE_INSTALL_LIBDIR} )
-    else()
-        install( PROGRAMS ${GUMBO_NAME} DESTINATION ${CMAKE_INSTALL_LIBDIR}/sigil )
+    if ( NOT USE_SYSTEM_GUMBO )
+        if( APPIMAGE_BUILD )
+            install( PROGRAMS ${GUMBO_NAME} DESTINATION ${CMAKE_INSTALL_LIBDIR} )
+        else()
+            install( PROGRAMS ${GUMBO_NAME} DESTINATION ${CMAKE_INSTALL_LIBDIR}/sigil )
+        endif()
     endif()
 
     if( APPIMAGE_BUILD )
@@ -676,5 +678,6 @@
     endif()
     install( DIRECTORY ${CMAKE_SOURCE_DIR}/src/Resource_Files/plugin_launchers/python/ DESTINATION ${SIGIL_SHARE_ROOT}/plugin_launchers/python )
-    install( DIRECTORY ${CMAKE_SOURCE_DIR}/src/Resource_Files/python3lib/ DESTINATION ${SIGIL_SHARE_ROOT}/python3lib )
+    install( DIRECTORY ${CMAKE_SOURCE_DIR}/src/Resource_Files/python3lib/ DESTINATION ${SIGIL_SHARE_ROOT}/python3lib
+        PATTERN "unidecode" EXCLUDE )
     install( FILES ${EXAMPLE_FILES} DESTINATION ${SIGIL_SHARE_ROOT}/examples/ )
 endif()
