The public header exposes std::vector in bounded_buffer::pop_all().

--- include/uhd/transport/bounded_buffer.hpp.orig
+++ include/uhd/transport/bounded_buffer.hpp
@@ -10,3 +10,4 @@
 #pragma once
 
+#include <vector>
 #include <uhd/transport/bounded_buffer.ipp> //detail
