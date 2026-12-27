$NetBSD$

Include the definitions of std::ostream and std::wstring_convert.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- rosidl_runtime_cpp/include/rosidl_runtime_cpp/traits.hpp.orig
+++ rosidl_runtime_cpp/include/rosidl_runtime_cpp/traits.hpp
@@ -18,7 +18,8 @@
 #include <codecvt>
 #include <cstdint>
 #include <iomanip>
-#include <iosfwd>
+#include <ostream>
+#include <locale>
 #include <string>
 #include <type_traits>
 
