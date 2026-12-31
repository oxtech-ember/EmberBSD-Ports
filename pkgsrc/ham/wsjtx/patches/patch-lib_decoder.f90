$NetBSD$

Keep sequential decoding valid when the compiler has no OpenMP runtime.
The OpenMP sentinel forms retain the threaded behavior when OpenMP is enabled.

Pass module procedures to the decoders.  Taking an internal procedure's
address makes LLVM Flang emit trampolines on the stack.  Keep the external
interface and share the request only for the lifetime of the decoder call.

--- lib/decoder.f90.orig
+++ lib/decoder.f90
@@ -1,3 +1,5 @@
-subroutine multimode_decoder(ss,id2,params,nfsample)
+! The decoder already saves state across calls.  Give its callbacks
+! module scope so passing them does not require stack trampolines.
+module multimode_callbacks
 
 !$ use omp_lib
@@ -58,8 +60,17 @@
   end type counting_q65_decoder
 
+  private
+  public :: run_decoder, params_block, NSMAX, NTMAX
+  type(params_block), pointer :: params
+  integer :: ios13, ncontest
+  logical :: bVHF
+
+contains
+
+  subroutine run_decoder(ss,id2,request,nfsample)
   logical first,firstsd !ft8md
   logical(1) lhoundprev !ft8md
   integer nutc,ndelay
-  type(params_block) :: params
+  type(params_block), target :: request
   data ndelay/0/
   data first/.true./ !ft8md
@@ -67,5 +78,5 @@
   data lhoundprev/.false./ !ft8md
   real ss(184,NSMAX)
-  logical baddata,newdat65,newdat9,single_decode,bVHF,bad0,newdat,ex
+  logical baddata,newdat65,newdat9,single_decode,bad0,newdat,ex
   logical lprinthash22
   integer*2 id2(NTMAX*12000)
@@ -88,4 +99,5 @@
   type(counting_q65_decoder) :: my_q65  
 
+  params => request
   if(.not.params%newdat .and. params%ntr.gt.ntr0) go to 800
   ntr0=params%ntr
@@ -254,5 +266,6 @@
            allsnrs=0
            allfreq=0.
-           numcores=omp_get_num_procs()
+           numcores=1
+!$         numcores=omp_get_num_procs()
            nuserthr=params%nmt
 
@@ -279,6 +292,6 @@
            endif
 
-           call omp_set_dynamic(.false.)
-           call omp_set_nested(.true.)
+!$         call omp_set_dynamic(.false.)
+!$         call omp_set_nested(.true.)
 
            nfa=params%nfa
@@ -1320,5 +1333,5 @@
   newdat9=params%newdat
 
-  call omp_set_dynamic(.true.)
+!$ call omp_set_dynamic(.true.)
 
 !$omp parallel sections num_threads(2) shared(ndecoded) if(.true.) !iif() needed on Mac
@@ -1408,7 +1421,6 @@
   if(ncontest.eq.6) close(19)
   if(params%nmode.eq.4 .or. params%nmode.eq.65 .or. params%nmode.eq.66) close(14)
-  return
-
-contains
+  nullify(params)
+  end subroutine run_decoder
 
   subroutine jt4_decoded(this,snr,dt,freq,have_sync,sync,is_deep,    &
@@ -1485,4 +1497,5 @@
     use jt65_decode
     implicit none
+    integer :: n
 
     class(jt65_decoder), intent(inout) :: this
@@ -1599,4 +1612,5 @@
     use ft8_decodevar
     implicit none
+    integer :: n
 
     class(ft8_decodervar), intent(inout) :: this
@@ -1700,4 +1714,5 @@
     use ft8_decode
     implicit none
+    integer :: n
 
     class(ft8_decoder), intent(inout) :: this
@@ -1953,3 +1968,13 @@
   end subroutine q65_decoded
 
+end module multimode_callbacks
+
+subroutine multimode_decoder(ss,id2,params,nfsample)
+  use multimode_callbacks, only: run_decoder, params_block, NSMAX, NTMAX
+  implicit none
+  real ss(184,NSMAX)
+  integer*2 id2(NTMAX*12000)
+  type(params_block) :: params
+  integer nfsample
+  call run_decoder(ss,id2,params,nfsample)
 end subroutine multimode_decoder
