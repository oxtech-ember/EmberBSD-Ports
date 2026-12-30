$NetBSD$

Import only the ISO C kinds used here and by astrosub. New Flang also exports unsigned kind aliases defined by this module.

--- lib/C_interface_module.f90.orig
+++ lib/C_interface_module.f90
@@ -17,7 +17,12 @@
 !     One FORALL statement reverted to a DO loop to avoid a gfortran 4.9.2 ICE
 !
 module C_interface_module
-  use, intrinsic :: ISO_C_Binding, &
+  use, intrinsic :: ISO_C_Binding, only: &
+       C_bool, C_double, C_char, C_NULL_char, C_NULL_ptr, C_associated, C_f_pointer, &
+       C_signed_char, C_short, C_int, C_long, C_long_long, C_size_t, C_intptr_t, C_intmax_t, &
+       C_int8_t, C_int16_t, C_int32_t, C_int64_t, &
+       C_int_least8_t, C_int_least16_t, C_int_least32_t, C_int_least64_t, &
+       C_int_fast8_t, C_int_fast16_t, C_int_fast32_t, C_int_fast64_t, &
                                 !     C type aliases for pointer derived types:
        C_ptr => C_ptr , &
        C_char_ptr => C_ptr, &
