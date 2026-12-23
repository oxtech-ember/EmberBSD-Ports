$NetBSD$

Use SMESH 9.16's imported target and its exported ID-width contract. Avoid
defining SALOME_USE_64BIT_IDS in the consumer because it can change the
headers seen by FreeCAD relative to the built SMESH library.

--- cMake/FreeCAD_Helpers/SetupSalomeSMESH.cmake.orig
+++ cMake/FreeCAD_Helpers/SetupSalomeSMESH.cmake
@@ -96,19 +96,13 @@

         else(NOT FREECAD_USE_EXTERNAL_SMESH)
-            find_package(SMESH CONFIG)
-            # If this definition is not set, linker errors will occur against SMESH on 64 bit machines.
-            if(CMAKE_SIZEOF_VOID_P EQUAL 8)
-                add_definitions(-DSALOME_USE_64BIT_IDS)
-            endif(CMAKE_SIZEOF_VOID_P EQUAL 8)
-            if(NOT SMESH_FOUND)
-                find_package(SMESH REQUIRED)
-                if(NOT SMESH_FOUND)
-                    message(ERROR "================\n"
-                                "SMESH not found.\n"
-                                "================\n")
-                endif()
+            find_package(SMESH CONFIG REQUIRED)
+            if(NOT TARGET SMESH::SMESH)
+                message(FATAL_ERROR "External SMESH must export target SMESH::SMESH")
             endif()
-            set (SMESH_INCLUDE_DIR ${SMESH_INCLUDE_PATH})
-            set(EXTERNAL_SMESH_LIBS ${SMESH_LIBRARIES})
+            if(CMAKE_SIZEOF_VOID_P EQUAL 8 AND NOT SMESH_USE_64BIT_IDS)
+                message(FATAL_ERROR "External SMESH must use 64-bit mesh IDs on a 64-bit target")
+            endif()
+            get_target_property(SMESH_INCLUDE_DIR SMESH::SMESH INTERFACE_INCLUDE_DIRECTORIES)
+            set(EXTERNAL_SMESH_LIBS SMESH::SMESH)

             include_directories(${SMESH_INCLUDE_DIR})
