$NetBSD$

Include the declaration of std::type_info for typeid with libc++.

--- sources/shiboken6/libshiboken/sbkcontainer.h.orig
+++ sources/shiboken6/libshiboken/sbkcontainer.h
@@ -11,6 +11,7 @@

 #include <iterator>
 #include <optional>
+#include <typeinfo>
 #include <utility>

 // Opaque container helpers
