$NetBSD$

Origin: EmberBSD (AI-assisted).
Keep the marshalled subject alive for GLib regex results.

--- gi/pygi-invoke.c.orig
+++ gi/pygi-invoke.c
@@ -673,6 +673,45 @@
     return py_out;
 }
 
+/* GMatchInfo borrows the UTF-8 buffer, not the Python unicode object.
+ * Move the allocation out of the call's cleanup list only when we have
+ * a Python result. Normal cleanup still handles errors and null results. */
+static void
+match_subject_free (PyObject *capsule)
+{
+    g_free (PyCapsule_GetPointer (capsule, "GLib.MatchInfo.subject"));
+}
+
+static int
+keep_match_subject (PyGIInvokeState *state, PyObject *result)
+{
+    PyGIMarshalCleanupData *cleanup;
+    PyObject *match, *owner;
+    int status;
+
+    if (state->function_ptr != (gpointer)g_regex_match
+        && state->function_ptr != (gpointer)g_regex_match_all
+        && state->function_ptr != (gpointer)g_regex_match_full
+        && state->function_ptr != (gpointer)g_regex_match_all_full)
+        return 0;
+
+    if (!PyTuple_Check (result) || PyTuple_GET_SIZE (result) != 2)
+        return 0;
+    match = PyTuple_GET_ITEM (result, 1);
+    if (Py_IsNone (match)) return 0;
+
+    /* Each method takes the subject immediately after the regex. */
+    cleanup = &state->args[1].from_py_arg_cleanup_data;
+    if (cleanup->data == NULL) return 0;
+    owner = PyCapsule_New (cleanup->data, "GLib.MatchInfo.subject",
+                           match_subject_free);
+    if (owner == NULL) return -1;
+    cleanup->data = NULL;
+    status = PyObject_SetAttrString (match, "_subject", owner);
+    Py_DECREF (owner);
+    return status;
+}
+
 PyObject *
 pygi_invoke_c_callable (PyGIFunctionCache *function_cache,
                         PyGIInvokeState *state, PyObject *const *py_args,
@@ -721,6 +760,8 @@
     }
 
     ret = _invoke_marshal_out_args (state, function_cache);
+    if (ret != NULL && keep_match_subject (state, ret) < 0)
+        Py_CLEAR (ret);
     pygi_marshal_cleanup_args_from_py (state, cache, /*success=*/TRUE);
     pygi_marshal_cleanup_args_to_py (state, cache, /*success=*/ret != NULL);
 
