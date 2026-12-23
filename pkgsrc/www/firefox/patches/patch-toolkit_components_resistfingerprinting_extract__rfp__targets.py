$NetBSD$

Use input file names in the generated comment. Keep build paths out of omni.ja.

--- toolkit/components/resistfingerprinting/extract_rfp_targets.py.orig
+++ toolkit/components/resistfingerprinting/extract_rfp_targets.py
@@ -1,5 +1,6 @@
 import re
 from collections import defaultdict
+from os.path import basename
 
 import buildconfig
 
@@ -88,7 +89,8 @@
     )
     output.write("// This is a generated file. Please do not edit.\n")
     output.write(
-        f"// See extract_rfp_targets.py, {targets_path}, {defaults_base_path}, {defaults_fpp_path} files instead.\n"
+        f"// See extract_rfp_targets.py, {basename(targets_path)}, "
+        f"{basename(defaults_base_path)}, {basename(defaults_fpp_path)} files instead.\n"
     )
     output.write(
         f"// Update channel is {buildconfig.substs['MOZ_UPDATE_CHANNEL']}, classified as{'' if is_nightly else ' not'} nightly\n\n"
