--- src/TagTemplate/TagTemplate.cpp.orig
+++ src/TagTemplate/TagTemplate.cpp
@@ -21,7 +21,7 @@
 #include <QCheckBox>
 #include <QGroupBox>
 #include <QLineEdit>
-#include <QRegExp>
+#include <QRegularExpression>
 
 /** TagTemplateWidget **/
 
@@ -493,18 +493,19 @@
     bool OK = true;
     QString oldVal = F->tagValue(theTag, "__NULL__");
     QString newVal = theValues[0]->theTagValue;
-    QRegExp subst("\\$\\[(.+)\\]");
-    subst.setMinimal(true);
+    const QRegularExpression subst("\\$\\[(.+?)\\]");
     int pos = 0;
-    while ((pos = subst.indexIn(newVal, pos)) != -1) {
+    QRegularExpressionMatch match = subst.match(newVal, pos);
+    while (match.hasMatch()) {
         Regexp = true;
-        QString rep = F->tagValue(subst.cap(1), "__NULL__");
+        QString rep = F->tagValue(match.captured(1), "__NULL__");
         if (rep == "__NULL__") {
             OK = false;
             break;
         }
-        newVal.replace(subst.cap(0), rep);
+        newVal.replace(match.captured(0), rep);
         pos += rep.length();
+        match = subst.match(newVal, pos);
     }
     if (!Regexp || (Regexp && OK)) {
         ((QLabel*)theMainWidget)->setText(QString("<b>%1</b>").arg(newVal));
