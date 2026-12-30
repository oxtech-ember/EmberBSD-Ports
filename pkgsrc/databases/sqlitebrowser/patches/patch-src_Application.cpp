$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/Application.cpp.orig
+++ src/Application.cpp
@@ -9,7 +9,6 @@
 #include <QFileInfo>
 #include <QProxyStyle>
 #include <QStyleOption>
-#include <QDesktopWidget>
 #include <QScreen>
 
 #include "Application.h"
