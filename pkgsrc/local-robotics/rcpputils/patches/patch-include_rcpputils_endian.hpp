$NetBSD$

Include the C++20 declaration of std::endian before the using declaration.

--- include/rcpputils/endian.hpp.orig
+++ include/rcpputils/endian.hpp
@@ -30,7 +30,7 @@
 #endif
 
 #if !defined(RCPPUTILS_NO_STD_ENDIAN)
-#include <type_traits>
+#include <bit>
 namespace rcpputils
 {
 using std::endian;
