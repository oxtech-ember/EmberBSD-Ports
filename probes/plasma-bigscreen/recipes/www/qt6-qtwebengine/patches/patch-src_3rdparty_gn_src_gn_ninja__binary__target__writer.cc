$NetBSD: patch-src_3rdparty_gn_src_gn_ninja__binary__target__writer.cc,v 1.1 2025/12/21 09:38:51 markd Exp $

Select the runtime library search option per toolchain.
Host generators on macOS load SDK libraries through @rpath.
NetBSD outputs use the ELF linker option.

--- src/3rdparty/gn/src/gn/ninja_binary_target_writer.cc.orig
+++ src/3rdparty/gn/src/gn/ninja_binary_target_writer.cc
@@ -353,10 +353,17 @@
     PathOutput lib_path_output(path_output_.current_dir(),
                                settings_->build_settings()->root_path_utf8(),
                                ESCAPE_NINJA_COMMAND);
+    const Value* os = settings_->base_config()->GetValue(variables::kCurrentOs);
     for (size_t i = 0; i < all_lib_dirs.size(); i++) {
       out << " " << tool->lib_dir_switch();
       lib_path_output.WriteDir(out, all_lib_dirs[i],
                                PathOutput::DIR_NO_LAST_SLASH);
+      if (os && (os->string_value() == "netbsd" || os->string_value() == "mac")) {
+        out << " " << (os->string_value() == "mac" ? "-Wl,-rpath,"
+                                                   : tool->lib_dir_Rswitch());
+        lib_path_output.WriteDir(out, all_lib_dirs[i],
+                                 PathOutput::DIR_NO_LAST_SLASH);
+      }
     }
   }
 
