$NetBSD$

Use the native Qt host utility when cross-compiling.

--- cmake/DrawpileTranslations.cmake.orig
+++ cmake/DrawpileTranslations.cmake
@@ -135,11 +135,18 @@
 function(bundle_translations out_files)
 	cmake_parse_arguments(PARSE_ARGV 1 ARG "" "NAME;OUTPUT_LOCATION" "QT;TARGETS")
 
-	find_program(
-		lconvert
-		NAMES "lconvert-qt${QT_VERSION_MAJOR}" "lconvert"
-		PATHS "/usr/lib/qt${QT_VERSION_MAJOR}/bin"
-		REQUIRED)
+	if(QT_HOST_PATH)
+		set(lconvert "${QT_HOST_PATH}/bin/lconvert")
+		if(NOT EXISTS "${lconvert}")
+			message(FATAL_ERROR "Qt host lconvert not found: ${lconvert}")
+		endif()
+	else()
+		find_program(
+			lconvert
+			NAMES "lconvert-qt${QT_VERSION_MAJOR}" "lconvert"
+			PATHS "/usr/lib/qt${QT_VERSION_MAJOR}/bin"
+			REQUIRED)
+	endif()
 
 	if(NOT ARG_NAME)
 		message(FATAL_ERROR "Missing required NAME for translation bundle")
