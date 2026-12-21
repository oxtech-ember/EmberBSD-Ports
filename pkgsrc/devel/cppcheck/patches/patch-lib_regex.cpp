$NetBSD$

Keep Cppcheck capabilities with shared current dependencies.
Origin: EmberBSD contributors (AI-assisted), not submitted upstream.

--- lib/regex.cpp.orig
+++ lib/regex.cpp
@@ -20,13 +20,11 @@
 
 #include "regex.h"
 
+#include <limits>
 #include <memory>
 #include <utility>
 
 #define PCRE2_CODE_UNIT_WIDTH 8
-#ifdef _WIN32
-#define PCRE2_STATIC
-#endif
 #include <pcre2.h>
 
 namespace {
@@ -90,31 +88,24 @@
         if (!mRe)
             return "regular expression has not been compiled yet";
 
-        // the match data is created per call since a Regex may be shared between threads
-        const std::unique_ptr<pcre2_match_data, decltype(&pcre2_match_data_free)> matchData(pcre2_match_data_create_from_pattern(mRe, nullptr), &pcre2_match_data_free);
-        if (!matchData)
-            return "failed to allocate PCRE2 match data";
-
-        const auto * const subject = reinterpret_cast<PCRE2_SPTR>(str.c_str());
-        const PCRE2_SIZE length = str.size();
-        PCRE2_SIZE pos = 0;
-        while (pos < length) {
-            const int rc = pcre2_match(mRe, subject, length, pos, 0, matchData.get(), nullptr);
-            if (rc == PCRE2_ERROR_NOMATCH)
+        if (str.size() > static_cast<std::size_t>(std::numeric_limits<int>::max()))
+            return "regular expression subject exceeds callback offset range";
+        using MatchData = std::unique_ptr<pcre2_match_data, decltype(&pcre2_match_data_free)>;
+        MatchData data(pcre2_match_data_create_from_pattern(mRe, nullptr), pcre2_match_data_free);
+        if (!data)
+            return pcre2ErrorToString(PCRE2_ERROR_NOMEMORY);
+        PCRE2_SIZE offset = 0;
+        uint32_t options = 0;
+        do {
+            const int result = pcre2_match(mRe, reinterpret_cast<PCRE2_SPTR>(str.data()),
+                                          str.size(), offset, options, data.get(), nullptr);
+            if (result == PCRE2_ERROR_NOMATCH)
                 return "";
-            if (rc < 0)
-                return pcre2ErrorToString(rc) + " (pos: " + std::to_string(pos) + ")";
-
-            const PCRE2_SIZE * const ovector = pcre2_get_ovector_pointer(matchData.get());
-            const PCRE2_SIZE pos1 = ovector[0];
-            const PCRE2_SIZE pos2 = ovector[1];
-
-            matchFn(static_cast<int>(pos1), static_cast<int>(pos2));
-
-            // continue at the end of the match - step forward on an empty match to avoid an endless loop
-            pos = (pos2 > pos1) ? pos2 : (pos2 + 1);
-        }
-
+            if (result < 0)
+                return pcre2ErrorToString(result) + " (pos: " + std::to_string(offset) + ")";
+            const PCRE2_SIZE* matches = pcre2_get_ovector_pointer(data.get());
+            matchFn(static_cast<int>(matches[0]), static_cast<int>(matches[1]));
+        } while (pcre2_next_match(data.get(), &offset, &options));
         return "";
     }
 }
