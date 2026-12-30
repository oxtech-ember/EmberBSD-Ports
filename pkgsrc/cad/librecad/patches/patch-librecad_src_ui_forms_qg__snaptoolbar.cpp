$NetBSD$

Qt 6 needs the complete QActionGroup type to convert the QActionGroup
parent argument to QObject.

--- librecad/src/ui/forms/qg_snaptoolbar.cpp.orig
+++ librecad/src/ui/forms/qg_snaptoolbar.cpp
@@ -23,6 +23,7 @@
 ** This copyright notice MUST APPEAR in all copies of the script!
 **
 **********************************************************************/
+#include <QActionGroup>
 #include <QContextMenuEvent>
 #include <QToolBar>
 
