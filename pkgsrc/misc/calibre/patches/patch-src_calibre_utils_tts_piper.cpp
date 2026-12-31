$NetBSD$

Ignore the eSpeak NG dot flag when matching the underlying clause punctuation.

--- src/calibre/utils/tts/piper.cpp.orig
+++ src/calibre/utils/tts/piper.cpp
@@ -35,6 +35,7 @@
 
 #define CLAUSE_TYPE_CLAUSE 0x00040000
 #define CLAUSE_TYPE_SENTENCE 0x00080000
+#define CLAUSE_DOT_AFTER_LAST_WORD 0x00400000
 
 #define CLAUSE_PERIOD (40 | CLAUSE_INTONATION_FULL_STOP | CLAUSE_TYPE_SENTENCE)
 #define CLAUSE_COMMA (20 | CLAUSE_INTONATION_COMMA | CLAUSE_TYPE_CLAUSE)
@@ -373,7 +374,7 @@
 categorize_terminator(int terminator) {
     const char *terminator_str = "";
     terminator &= 0x000FFFFF;
-    switch (terminator) {
+    switch (terminator & ~CLAUSE_DOT_AFTER_LAST_WORD) {
         case CLAUSE_PERIOD: terminator_str = "."; break;
         case CLAUSE_QUESTION: terminator_str = "?"; break;
         case CLAUSE_EXCLAMATION: terminator_str = "!"; break;
