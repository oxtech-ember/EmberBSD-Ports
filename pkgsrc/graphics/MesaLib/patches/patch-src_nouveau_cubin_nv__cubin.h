$NetBSD$

Use the libelf handle typedef on platforms where its struct tag differs.

Origin: EmberBSD (AI-assisted). Local patch for Mesa 26.3.1.

--- src/nouveau/cubin/nv_cubin.h.orig
+++ src/nouveau/cubin/nv_cubin.h
@@ -6,12 +6,11 @@
 #ifndef NV_CUBIN_PARSER_H
 #define NV_CUBIN_PARSER_H 1
 
+#include <libelf.h>
 #include <stdbool.h>
 #include <stddef.h>
 #include <stdint.h>
 
-struct Elf;
-
 struct nv_cubin_function_param_info {
    uint32_t index;
    uint16_t ordinal;
@@ -46,7 +45,7 @@
 };
 
 struct nv_cubin_module {
-   struct Elf *elf;
+   Elf *elf;
    size_t shstrndx; /* section header string table index */
 
    uint32_t abi;
