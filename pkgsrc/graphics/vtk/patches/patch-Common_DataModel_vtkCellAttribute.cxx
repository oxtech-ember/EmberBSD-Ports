$NetBSD$

Use PEGTL 4 views, iterator ranges and position-aware diagnostics.
Origin: EmberBSD (AI-assisted).

--- Common/DataModel/vtkCellAttribute.cxx.orig
+++ Common/DataModel/vtkCellAttribute.cxx
@@ -348,5 +348,5 @@
     (void)exp;
     (void)halfspace;
-    base = in.string();
+    base = std::string(in.begin(), in.end());
   }
 };
@@ -409,5 +409,5 @@
     static std::string nine("⁹");
     exp = 0.0;
-    std::string source = in.string();
+    std::string source = std::string(in.begin(), in.end());
     std::size_t loc = 0;
     while (loc < source.size())
@@ -461,5 +461,5 @@
       {
         exp = 0.0;
-        vtkGenericWarningMacro("Bad token at " << loc << " of '" << in.string() << "'.");
+        vtkGenericWarningMacro("Bad token at " << loc << " of '" << std::string(in.begin(), in.end()) << "'.");
         return;
       }
@@ -479,5 +479,5 @@
     (void)base;
     (void)exp;
-    halfspace = (in.string() == "⁺" ? 1 : -1);
+    halfspace = (std::string(in.begin(), in.end()) == "⁺" ? 1 : -1);
   }
 };
@@ -587,17 +587,14 @@
   exp = 0.0;
   halfspace = 0;
-  tao::pegtl::string_input<> in(space, "constructRule");
+  tao::pegtl::text_view_input<> in(space.data(), space.data() + space.size());
   try
   {
     tao::pegtl::parse<SpaceGrammar, SpaceAction>(in, base, exp, halfspace);
   }
-  catch (tao::pegtl::parse_error& err)
+  catch (const tao::pegtl::parse_error_base& err)
   {
     if (!quiet)
     {
-      const auto p = err.positions.front();
-      vtkGenericWarningMacro("Attribute Space: " << err.what() << "\n"
-                                                 << in.line_at(p) << "\n"
-                                                 << std::string(p.byte_in_line, ' ') << "^\n");
+      vtkGenericWarningMacro("Attribute Space: " << err.what() << "\n" << space);
     }
     return false;
