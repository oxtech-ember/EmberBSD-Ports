$NetBSD$

Keep GMP pkg-config flags independent of the buildlink staging directory.
Origin: EmberBSD (AI-assisted).

--- cmake/Modules/FindGMP.cmake.orig
+++ cmake/Modules/FindGMP.cmake
@@ -9,7 +9,7 @@
     HINTS ${PC_GMP_INCLUDEDIR}
     PATHS ${CMAKE_INSTALL_PREFIX}/include /usr/local/include /usr/include)
 set(GMP_INCLUDE_DIRS ${GMP_INCLUDE_DIR})
-set(GMP_PC_ADD_CFLAGS "-I${GMP_INCLUDE_DIR}")
+set(GMP_PC_ADD_CFLAGS "-I${CMAKE_INSTALL_PREFIX}/include")
 
 find_library(
     GMPXX_LIBRARY
