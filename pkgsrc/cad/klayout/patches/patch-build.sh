$NetBSD$

build.sh has already checked the working directory and sourced this file.

--- build.sh.orig
+++ build.sh
@@ -606,7 +606,7 @@
 mkdir -p $BUILD
 
 # source the version script
-. $(dirname $(which $0))/version.sh
+. ./version.sh
 
 # qmake needs absolute paths, so we get them now:
 #   OSX does not have `readlink -f` command. Use equivalent Perl script.
