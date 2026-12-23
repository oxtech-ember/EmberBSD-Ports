$NetBSD$

Use the pciutils library from pkg-config before the unrelated NetBSD libpci.
Origin: EmberBSD (AI-assisted).

--- cmake/finders/FindLibpci.cmake.orig
+++ cmake/finders/FindLibpci.cmake
@@ -55,5 +55,5 @@
 find_library(
   Libpci_LIBRARY
-  NAMES libpci pci
+  NAMES ${PC_Libpci_LIBRARIES} libpci pci
   HINTS ${PC_Libpci_LIBRARY_DIRS}
   PATHS /usr/lib /usr/local/lib
