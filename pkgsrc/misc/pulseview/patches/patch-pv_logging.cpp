$NetBSD$

Use the Qt 6 split behavior enum.

--- pv/logging.cpp.orig
+++ pv/logging.cpp
@@ -191,7 +191,7 @@
 	char *text = g_strdup_vprintf(format, args);
 
 	QString s = QString::fromUtf8(text);
-	for (QString& substring : s.split("\n", QString::SkipEmptyParts))
+	for (QString& substring : s.split("\n", Qt::SkipEmptyParts))
 			logging.log(substring, LogSource_srd);
 	g_free(text);
 
