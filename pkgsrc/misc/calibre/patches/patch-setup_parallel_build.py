$NetBSD$

Respect the package build job budget.

--- setup/parallel_build.py.orig
+++ setup/parallel_build.py
@@ -25,7 +25,7 @@
     cwd: str | None
 
 
-cpu_count = min(16, max(1, os.cpu_count()))
+cpu_count = min(16, max(1, int(os.environ.get('CALIBRE_BUILD_JOBS', os.cpu_count() or 1))))
 
 
 def run_worker(job, decorate=True):
