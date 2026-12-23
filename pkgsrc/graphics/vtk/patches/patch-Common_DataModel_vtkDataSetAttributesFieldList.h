$NetBSD$

Include the header that declares std::vector.
Origin: EmberBSD (AI-assisted).

--- Common/DataModel/vtkDataSetAttributesFieldList.h.orig
+++ Common/DataModel/vtkDataSetAttributesFieldList.h
@@ -50,4 +50,5 @@
 #include <functional> // for std::function
 #include <memory>     // for unique_ptr
+#include <vector>

 VTK_ABI_NAMESPACE_BEGIN
