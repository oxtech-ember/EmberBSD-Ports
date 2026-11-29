$NetBSD$

Preserve Qt Markdown feature semantics with md4c 0.6 (EmberBSD, AI-assisted).

--- src/gui/text/qtextmarkdownimporter.cpp.orig
+++ src/gui/text/qtextmarkdownimporter.cpp
@@ -170,7 +170,8 @@
     MD_PARSER callbacks = {
         0, // abi_version
-        unsigned(m_features) & unsigned(0xFFEFFFFF), // exclude MD_FLAG_FOOTNOTES: unsupported in Qt
+        unsigned(m_features) & unsigned(0xFFEFFFFF) &
+                ~unsigned(QTextMarkdownImporter::FeatureFrontMatter), // exclude unsupported flags
         &CbEnterBlock,
         &CbLeaveBlock,
         &CbEnterSpan,
         &CbLeaveSpan,
