$NetBSD$

Pass an unambiguous UTF-8 std::string to Boost.Filesystem.

--- src/QtUtils.cpp.orig
+++ src/QtUtils.cpp
@@ -33,7 +33,7 @@
 #ifdef Q_OS_WIN
 		return boost::filesystem::path(input.toStdWString());
 #else
-		return boost::filesystem::path(input.toUtf8());
+		return boost::filesystem::path(input.toStdString());
 #endif
 	}
 
