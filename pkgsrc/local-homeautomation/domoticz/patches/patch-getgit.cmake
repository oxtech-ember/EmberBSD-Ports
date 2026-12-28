$NetBSD$

Allow building the official release archive without Git metadata.
Origin: EmberBSD contributors (AI-assisted).

--- getgit.cmake.orig
+++ getgit.cmake
@@ -2,10 +2,7 @@
 # please take into account, that the variable 'SOURCE_DIR' has been defined by the caller
 
 # the git.cmake module is part of the standard distribution
-find_package(Git)
-if(NOT GIT_FOUND)
-  MESSAGE(FATAL_ERROR "Git not found!.")
-endif()
+find_package(Git QUIET)
 
 MACRO(History_GET_REVISION variable)
   IF(EXISTS ${CMAKE_SOURCE_DIR}/History.txt)
@@ -51,27 +48,33 @@
     OUTPUT_STRIP_TRAILING_WHITESPACE)
 ENDMACRO(Gitversion_CHECK_DIRTY)
 
-Gitversion_GET_REVISION("${SOURCE_DIR}" ProjectRevision)
-IF(NOT ProjectRevision)
+IF(GIT_FOUND AND EXISTS "${SOURCE_DIR}/.git")
+  Gitversion_GET_REVISION("${SOURCE_DIR}" ProjectRevision)
+  IF(NOT ProjectRevision)
+    History_GET_REVISION(ProjectRevision)
+  ELSE(NOT ProjectRevision)
+    MATH(EXPR ProjectRevision "${ProjectRevision}+2107")
+  ENDIF(NOT ProjectRevision)
+  Gitversion_GET_HASH("${SOURCE_DIR}" ProjectHash)
+  IF(NOT ProjectHash)
+    MESSAGE(STATUS "Failed to get ProjectHash from git, set it to 0")
+    set (ProjectHash 0)
+  ENDIF(NOT ProjectHash)
+  Gitversion_GET_DATE("${SOURCE_DIR}" ProjectDate)
+  IF(NOT ProjectDate)
+    MESSAGE(STATUS "Failed to get ProjectDate from git, set it to 0")
+    set (ProjectDate 0)
+  ENDIF(NOT ProjectDate)
+  Gitversion_CHECK_DIRTY("${SOURCE_DIR}" ProjectDirty)
+  IF(ProjectDirty)
+    MESSAGE(STATUS "domoticz has been modified locally: adding "-modified" to hash")
+    set (ProjectHash "${ProjectHash}-modified")
+  ENDIF(ProjectDirty)
+ELSE()
   History_GET_REVISION(ProjectRevision)
-ELSE(NOT ProjectRevision)
-  MATH(EXPR ProjectRevision "${ProjectRevision}+2107")
-ENDIF(NOT ProjectRevision)
-Gitversion_GET_HASH("${SOURCE_DIR}" ProjectHash)
-IF(NOT ProjectHash)
-  MESSAGE(STATUS "Failed to get ProjectHash from git, set it to 0")
-  set (ProjectHash 0)
-ENDIF(NOT ProjectHash)
-Gitversion_GET_DATE("${SOURCE_DIR}" ProjectDate)
-IF(NOT ProjectDate)
-  MESSAGE(STATUS "Failed to get ProjectDate from git, set it to 0")
-  set (ProjectDate 0)
-ENDIF(NOT ProjectDate)
-Gitversion_CHECK_DIRTY("${SOURCE_DIR}" ProjectDirty)
-IF(ProjectDirty)
-  MESSAGE(STATUS "domoticz has been modified locally: adding \"-modified\" to hash")
-  set (ProjectHash "${ProjectHash}-modified")
-ENDIF(ProjectDirty)
+  set(ProjectHash 0)
+  set(ProjectDate 0)
+ENDIF()
 
 # write a file with the APPVERSION define
 file(WRITE ${SOURCE_DIR}/appversion.h.txt "#define APPVERSION ${ProjectRevision}\n#define APPHASH \"${ProjectHash}\"\n#define APPDATE ${ProjectDate}\n")
