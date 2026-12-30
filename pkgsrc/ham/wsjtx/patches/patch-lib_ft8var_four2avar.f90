$NetBSD$

Use the shared FFTW Fortran declarations from the buildlink include path.

--- lib/ft8var/four2avar.f90.orig
+++ lib/ft8var/four2avar.f90
@@ -28,8 +28,8 @@
   integer*8 plan(NPMAX)                  !Pointers to stored plans
   logical found_plan
   data nplan/0/                          !Number of stored plans
   common/patience/npatience,nthreads     !Patience and threads for FFTW plans
-  include '/lib/fftw3.f90'                    !FFTW definitions
+  include 'fftw3.f'                          !FFTW definitions
   save plan,nplan,nn,ns,nf,nl
 
   if(nfft.lt.0) go to 999
