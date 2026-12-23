$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindLibspeexdsp.cmake.orig
+++ cmake/finders/FindLibspeexdsp.cmake
@@ -56,5 +56,5 @@
       set_property(TARGET SpeexDSP::Libspeexdsp PROPERTY IMPORTED_SONAME "${_output}")
     endif()
-  elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+  elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
     execute_process(
       COMMAND sh -c "objdump -p '${Libspeexdsp_LIBRARY}' | grep SONAME"
@@ -100,5 +100,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Libspeexdsp_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Libspeexdsp_ERROR_REASON "Ensure that libspeexdsp is installed on the system.")
 endif()
