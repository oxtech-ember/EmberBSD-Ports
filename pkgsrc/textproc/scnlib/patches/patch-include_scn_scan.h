$NetBSD$

Use the public pointer accessor for libc++ iterators.

--- include/scn/scan.h.orig
+++ include/scn/scan.h
@@ -240,7 +240,7 @@
     SCN_FORCE_INLINE static constexpr auto to_address(
         const std::__wrap_iter<Elem*>& it) noexcept
     {
-        return it.base();
+        return it.operator->();
     }
 };
 #endif
