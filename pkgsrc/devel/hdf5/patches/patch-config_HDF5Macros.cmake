$NetBSD$

--- config/HDF5Macros.cmake.orig
+++ config/HDF5Macros.cmake
@@ -148,6 +148,11 @@
 #    either file, since the compiler variables are only set once the language
 #    is enabled.
 macro (H5_SET_LANG_SETTINGS)
+  # Keep cross-tool paths out of generated build and install metadata.
+  get_filename_component (HDF5_SETTINGS_C_COMPILER "${CMAKE_C_COMPILER}" NAME)
+  get_filename_component (HDF5_SETTINGS_CXX_COMPILER "${CMAKE_CXX_COMPILER}" NAME)
+  get_filename_component (HDF5_SETTINGS_AR "${CMAKE_AR}" NAME)
+  get_filename_component (HDF5_SETTINGS_RANLIB "${CMAKE_RANLIB}" NAME)
   set (H5_FORTRAN_COMPILER "")
   set (H5_FORTRAN_MODULE_DIR "")
   set (H5_FORTRAN_SHARED_LIB NO)
