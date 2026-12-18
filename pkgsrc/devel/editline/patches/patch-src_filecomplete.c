$NetBSD$

Release every generated completion when allocating the result array fails.
Both array growth and common-prefix allocation can fail after strings exist.
Local EmberBSD Ports fix, prepared with AI assistance. Not submitted upstream.
Regression: files/completion-oom.c, linked against the actual static library.

Add EL_MATCH_HIDDEN_FILES and FN_MATCH_HIDDEN_FILES for NetBSD-current sh(1)
dotglob completion. Origin: NetBSD/src bf8158378446 and 0e5b7997a038
(christos@, 2026-08-15). The library ABI and exported symbols do not change.

--- src/filecomplete.c.orig
+++ src/filecomplete.c
@@ -50,6 +50,9 @@
 #include "el.h"
 #include "filecomplete.h"
 
+// XXX Fixme: should not be global, but would require an API bump
+static int match_hidden_files;
+
 static const wchar_t break_chars[] = L" \t\n\"\\'`@$><=;|&{(";
 
 /********************************/
@@ -402,8 +405,12 @@
 
 	/* find the match */
 	while ((entry = readdir(dir)) != NULL) {
-		/* skip . and .. */
-		if (entry->d_name[0] == '.' && (!entry->d_name[1]
+		/*
+		 * skip . and .., if we are not matching hidden_files and
+		 * the current filename does not start with a .
+		 */
+		if ((filename[0] != '.' && !match_hidden_files) &&
+		    entry->d_name[0] == '.' && (!entry->d_name[1]
 		    || (entry->d_name[1] == '.' && !entry->d_name[2])))
 			continue;
 		if (filename_len == 0)
@@ -477,8 +484,8 @@
 			nmatch_list = el_realloc(match_list,
 			    match_list_len * sizeof(*nmatch_list));
 			if (nmatch_list == NULL) {
-				el_free(match_list);
-				return NULL;
+				el_free(retstr);
+				goto nomem;
 			}
 			match_list = nmatch_list;
 
@@ -501,10 +508,8 @@
 	}
 
 	retstr = el_calloc(max_equal + 1, sizeof(*retstr));
-	if (retstr == NULL) {
-		el_free(match_list);
-		return NULL;
-	}
+	if (retstr == NULL)
+		goto nomem;
 	(void)strlcpy(retstr, match_list[1], max_equal + 1);
 	match_list[0] = retstr;
 
@@ -512,6 +517,12 @@
 	match_list[matches + 1] = NULL;
 
 	return match_list;
+
+nomem:
+	for (i = 1; i <= matches; i++)
+		el_free(match_list[i]);
+	el_free(match_list);
+	return NULL;
 }
 
 /*
@@ -669,6 +680,7 @@
 	int retval = CC_NORM;
 	int do_unescape = flags & FN_QUOTE_MATCH;
 
+	match_hidden_files = flags & FN_MATCH_HIDDEN_FILES;
 	if (el->el_state.lastcmd == el->el_state.thiscmd)
 		what_to_do = '?';
 
