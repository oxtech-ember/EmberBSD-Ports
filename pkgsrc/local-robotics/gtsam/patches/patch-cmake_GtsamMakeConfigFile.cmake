$NetBSD$

Generate separate include paths for build-tree and installed consumers.

--- cmake/GtsamMakeConfigFile.cmake.orig
+++ cmake/GtsamMakeConfigFile.cmake
@@ -43,13 +43,16 @@
 	# Config file. RELATIVE_PATH needs the full path hence install prefix is specified.
 	file(RELATIVE_PATH CONF_REL_INCLUDE_DIR "${CMAKE_INSTALL_PREFIX}/${DEF_INSTALL_CMAKE_DIR}" "${CMAKE_INSTALL_FULL_INCLUDEDIR}")
 	file(RELATIVE_PATH CONF_REL_LIB_DIR "${CMAKE_INSTALL_PREFIX}/${DEF_INSTALL_CMAKE_DIR}" "${CMAKE_INSTALL_PREFIX}/lib")
+	set(CONF_INCLUDE_DIR "${GTSAM_SOURCE_DIR}")
 	configure_file(${GTSAM_CONFIG_TEMPLATE_PATH}/Config.cmake.in "${PROJECT_BINARY_DIR}/${PACKAGE_NAME}Config.cmake" @ONLY)
+	set(CONF_INCLUDE_DIR "\${OUR_CMAKE_DIR}/${CONF_REL_INCLUDE_DIR}")
+	configure_file(${GTSAM_CONFIG_TEMPLATE_PATH}/Config.cmake.in "${PROJECT_BINARY_DIR}/CMakeFiles/${PACKAGE_NAME}Config.cmake" @ONLY)
 	message(STATUS "Wrote ${PROJECT_BINARY_DIR}/${PACKAGE_NAME}Config.cmake")
 
 	# Install config, version and exports files (for find scripts)
 	install(
 		FILES
-			"${PROJECT_BINARY_DIR}/${PACKAGE_NAME}Config.cmake"
+			"${PROJECT_BINARY_DIR}/CMakeFiles/${PACKAGE_NAME}Config.cmake"
 			"${PROJECT_BINARY_DIR}/${PACKAGE_NAME}ConfigVersion.cmake"
 		DESTINATION
 			"${DEF_INSTALL_CMAKE_DIR}"
