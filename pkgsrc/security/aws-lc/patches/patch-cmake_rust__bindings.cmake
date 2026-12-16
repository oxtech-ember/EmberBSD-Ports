$NetBSD$

Generate target bindings during the normal parallel build. The nested
install-time build loses the selected make flags and ignores failures.
Origin: EmberBSD contributors (AI-assisted).

--- cmake/rust_bindings.cmake.orig
+++ cmake/rust_bindings.cmake
@@ -223,6 +223,5 @@
     VERBATIM
   )
 
-  # Create target for bindings generation (not part of ALL; built on-demand or via install)
-  add_custom_target(rust_bindings DEPENDS "${ARG_OUTPUT_FILE}")
-endfunction()
+  add_custom_target(rust_bindings ALL DEPENDS "${ARG_OUTPUT_FILE}")
+endfunction()
