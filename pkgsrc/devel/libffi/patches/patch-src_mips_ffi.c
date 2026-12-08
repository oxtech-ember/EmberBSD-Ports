$NetBSD: patch-src_mips_ffi.c,v 1.3 2024/02/18 20:55:51 adam Exp $

Fixes to support the various NetBSD mips ports.

--- src/mips/ffi.c.orig
+++ src/mips/ffi.c
@@ -614,6 +614,7 @@
               cif->flags += n32_fp_type (t) << (arg_reg * FFI_FLAG_BITS);
 	    arg_reg++;
 	    break;
+#ifdef __mips64
           case FFI_TYPE_LONGDOUBLE:
             /* Align it.  */
             arg_reg = FFI_ALIGN(arg_reg, 2);
@@ -693,6 +694,8 @@
 	      }
 	    break;
 
+#endif
+
 	  case FFI_TYPE_STRUCT:
             loc = arg_reg * FFI_SIZEOF_ARG;
 	    cif->flags += calc_n32_struct_flags(soft_float || index >= nfixedargs,
@@ -753,6 +756,7 @@
 	  cif->flags += n32_fp_type (cif->rtype) << (FFI_FLAG_BITS * 8);
 	break;
 
+#ifdef __mips64
       case FFI_TYPE_LONGDOUBLE:
 	/* Long double is returned as if it were a struct containing
 	   two doubles.  */
@@ -810,6 +814,7 @@
       case FFI_TYPE_SINT64:
 	cif->flags += FFI_TYPE_UINT64 << (FFI_FLAG_BITS * 8);
 	break;
+#endif
       default:
 	cif->flags += cif->rtype->type << (FFI_FLAG_BITS * 8);
 	break;
