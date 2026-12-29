$NetBSD$

Set the imported FFTW target's interface to the include directory, not the
library file.

--- cmake/Findfftw3f.cmake.orig
+++ cmake/Findfftw3f.cmake
@@ -27,6 +27,6 @@
 if (fftw3f_FOUND AND NOT TARGET fftw::fftw)
     add_library(fftw::fftw IMPORTED SHARED)
     set_property(TARGET fftw::fftw PROPERTY IMPORTED_LOCATION ${fftw3f_LIBRARY})
-    target_include_directories(fftw::fftw INTERFACE ${fftw3f_LIBRARY})
+    target_include_directories(fftw::fftw INTERFACE ${fftw3f_INCLUDE_DIR})
 endif()
 
