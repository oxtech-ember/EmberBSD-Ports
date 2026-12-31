# Make GN response-file names use the toolchain output namespace without embedding the absolute build path.

--- src/3rdparty/gn/src/gn/ninja_action_target_writer.cc.orig
+++ src/3rdparty/gn/src/gn/ninja_action_target_writer.cc
@@ -154,7 +154,11 @@
     // each invocation of the rule gets a different response file. This isn't
     // strictly necessary for regular one-shot actions, but it's easier to
     // just always define unique_name.
-    std::string rspfile = custom_rule_name;
+    // Qt's toolchain label contains the absolute build directory. Use the
+    // same per-toolchain namespace as Ninja outputs to stay within NAME_MAX.
+    std::string rspfile = target_->label().GetUserVisibleName(false);
+    base::ReplaceChars(rspfile, ":/()+", "_", &rspfile);
+    rspfile = target_->settings()->toolchain_output_subdir().value() + rspfile;
     if (!target_->sources().empty())
       rspfile += ".$unique_name";
     rspfile += ".rsp";
