$NetBSD$

Include the declaration of std::strtod with libc++.
Origin: EmberBSD (AI-assisted).

--- include/SoapySDR/Types.hpp.orig
+++ include/SoapySDR/Types.hpp
@@ -12,6 +12,7 @@
 #pragma once
 #include <SoapySDR/Config.hpp>
 #include <SoapySDR/Types.h>
+#include <cstdlib>
 #include <cstring>
 #include <type_traits>
 #include <vector>
