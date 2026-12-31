$NetBSD$

Remove the deprecated no-op GIL initializer for Python 3.15.

--- srd.c.orig
+++ srd.c
@@ -277,9 +277,6 @@
 		}
 	}
 
-	/* Initialize the Python GIL (this also happens to acquire it). */
-	PyEval_InitThreads();
-
 	/* Release the GIL (ignore return value, we don't need it here). */
 	(void)PyEval_SaveThread();
 
