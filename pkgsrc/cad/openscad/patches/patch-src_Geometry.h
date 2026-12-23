$NetBSD$

Include the declaration of assert before use.
Origin: EmberBSD (AI-assisted).

--- src/Geometry.h.orig
+++ src/Geometry.h
@@ -1,4 +1,5 @@
 #pragma once

+#include <cassert>
 #include <stddef.h>
 #include <string>
