--- src/ImportExport/ImportOSM.cpp.orig
+++ src/ImportExport/ImportOSM.cpp
@@ -19,8 +19,7 @@
 #include <QMessageBox>
 #include <QProgressBar>
 #include <QProgressDialog>
-#include <QDomDocument>
-#include <QXmlAttributes>
+#include <QXmlStreamReader>
 
 
 OSMHandler::OSMHandler(Document* aDoc, Layer* aLayer, Layer* aConflict)
@@ -28,34 +27,39 @@
 {
 }
 
-void OSMHandler::parseTag(const QXmlAttributes &atts)
+static QString xmlAttribute(const QXmlStreamAttributes& atts, const QString& name)
+{
+    return atts.value(name).toString();
+}
+
+void OSMHandler::parseTag(const QXmlStreamAttributes &atts)
 {
     if (!Current) return;
 
-    Current->setTag(atts.value("k"),atts.value("v"));
-}
-
-void parseStandardAttributes(const QXmlAttributes& atts, Feature* F)
-{
-#ifndef FRISIUS_BUILD
-    QString ts = atts.value("timestamp");
+    Current->setTag(xmlAttribute(atts, "k"),xmlAttribute(atts, "v"));
+}
+
+void parseStandardAttributes(const QXmlStreamAttributes& atts, Feature* F)
+{
+#ifndef FRISIUS_BUILD
+    QString ts = xmlAttribute(atts, "timestamp");
     QDateTime time = QDateTime::fromString(ts.left(19), Qt::ISODate);
     if (!time.isValid())
         time = QDateTime::currentDateTime();
-    QString user = atts.value("user");
+    QString user = xmlAttribute(atts, "user");
     F->setTime(time);
     F->setUser(user);
-    QString version = atts.value("version");
+    QString version = xmlAttribute(atts, "version");
     if (!version.isEmpty())
         F->setVersionNumber(version.toInt());
 #endif
 }
 
-void OSMHandler::parseNode(const QXmlAttributes& atts)
-{
-    qreal Lat = atts.value("lat").toDouble();
-    qreal Lon = atts.value("lon").toDouble();
-    QString id = atts.value("id");
+void OSMHandler::parseNode(const QXmlStreamAttributes& atts)
+{
+    qreal Lat = xmlAttribute(atts, "lat").toDouble();
+    qreal Lon = xmlAttribute(atts, "lon").toDouble();
+    QString id = xmlAttribute(atts, "id");
     Node* Pt = CAST_NODE(theDocument->getFeature(IFeature::FId(IFeature::Point, id.toLongLong())));
     if (Pt)
     {
@@ -133,19 +137,19 @@
         Current = NULL;
 }
 
-void OSMHandler::parseNd(const QXmlAttributes& atts)
+void OSMHandler::parseNd(const QXmlStreamAttributes& atts)
 {
     Way* R = dynamic_cast<Way*>(Current);
     if (!R) return;
-    Node *Part = Feature::getNodeOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::Point, atts.value("ref").toLongLong()));
+    Node *Part = Feature::getNodeOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::Point, xmlAttribute(atts, "ref").toLongLong()));
     if (NewFeature)
         R->add(Part);
 }
 
-void OSMHandler::parseWay(const QXmlAttributes& atts)
-{
-    QString id = atts.value("id");
-    QString ts = atts.value("timestamp"); ts.truncate(19);
+void OSMHandler::parseWay(const QXmlStreamAttributes& atts)
+{
+    QString id = xmlAttribute(atts, "id");
+    QString ts = xmlAttribute(atts, "timestamp"); ts.truncate(19);
     Way* R = CAST_WAY(theDocument->getFeature(IFeature::FId(IFeature::LineString, id.toLongLong())));
     if (R)
     {
@@ -215,28 +219,28 @@
         Current = NULL;
 }
 
-void OSMHandler::parseMember(const QXmlAttributes& atts)
+void OSMHandler::parseMember(const QXmlStreamAttributes& atts)
 {
     Relation* R = dynamic_cast<Relation*>(Current);
     if (!R)
         return;
-    QString Type = atts.value("type");
+    QString Type = xmlAttribute(atts, "type");
     Feature* F = 0;
     if (Type == "node")
-        F = Feature::getNodeOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::Point, atts.value("ref").toLongLong()));
+        F = Feature::getNodeOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::Point, xmlAttribute(atts, "ref").toLongLong()));
     else if (Type == "way")
-        F = Feature::getWayOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::LineString, atts.value("ref").toLongLong()));
+        F = Feature::getWayOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::LineString, xmlAttribute(atts, "ref").toLongLong()));
     else if (Type == "relation")
-        F = Feature::getRelationOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::OsmRelation, atts.value("ref").toLongLong()));
+        F = Feature::getRelationOrCreatePlaceHolder(theDocument, theLayer, IFeature::FId(IFeature::OsmRelation, xmlAttribute(atts, "ref").toLongLong()));
 
     if (F && F != R)
-        R->add(atts.value("role"),F);
-}
-
-void OSMHandler::parseRelation(const QXmlAttributes& atts)
-{
-    QString id = atts.value("id");
-    QString ts = atts.value("timestamp"); ts.truncate(19);
+        R->add(xmlAttribute(atts, "role"),F);
+}
+
+void OSMHandler::parseRelation(const QXmlStreamAttributes& atts)
+{
+    QString id = xmlAttribute(atts, "id");
+    QString ts = xmlAttribute(atts, "timestamp"); ts.truncate(19);
     Relation* R = CAST_RELATION(theDocument->getFeature(IFeature::FId(IFeature::OsmRelation, id.toLongLong())));
     if (R)
     {
@@ -306,7 +310,7 @@
         Current = NULL;
 }
 
-bool OSMHandler::startElement ( const QString &, const QString & /* localName */, const QString & qName, const QXmlAttributes & atts )
+void OSMHandler::startElement(const QString& qName, const QXmlStreamAttributes& atts)
 {
     if (qName == "tag")
         parseTag(atts);
@@ -320,14 +324,37 @@
         parseMember(atts);
     else if (qName == "relation")
         parseRelation(atts);
-    return true;
-}
-
-bool OSMHandler::endElement ( const QString &, const QString & /* localName */, const QString & qName )
+}
+
+void OSMHandler::endElement(const QString& qName)
 {
     if (qName == "node")
         Current = 0;
-    return true;
+}
+
+static bool parseOSM(QIODevice& file, OSMHandler& handler,
+                     QProgressDialog* dialog = nullptr, QProgressBar* bar = nullptr)
+{
+    QXmlStreamReader reader(&file);
+    qint64 lastEventsPos = file.pos();
+    while (!reader.atEnd()) {
+        reader.readNext();
+        if (reader.isStartElement())
+            handler.startElement(reader.name().toString(), reader.attributes());
+        else if (reader.isEndElement())
+            handler.endElement(reader.name().toString());
+
+        const qint64 pos = file.pos();
+        if (bar)
+            bar->setValue(pos);
+        if (pos - lastEventsPos >= 20480) {
+            qApp->processEvents();
+            if (dialog && dialog->wasCanceled())
+                return false;
+            lastEventsPos = pos;
+        }
+    }
+    return !reader.hasError();
 }
 
 static bool downloadToResolve(const QList<Feature*>& Resolution, QWidget* aParent, Document* theDocument, Layer* theLayer, Downloader* theDownloader)
@@ -361,21 +388,8 @@
 
                 OSMHandler theHandler(theDocument,theLayer,NULL);
 
-                QXmlSimpleReader xmlReader;
-                xmlReader.setContentHandler(&theHandler);
-                QXmlInputSource source;
-                QByteArray buf(File.read(10240));
-                source.setData(buf);
-                xmlReader.parse(&source,true);
-                while (!File.atEnd())
-                {
-                    QByteArray buf(File.read(20480));
-                    source.setData(buf);
-                    xmlReader.parseContinue();
-                    qApp->processEvents();
-                    if (dlg && dlg->wasCanceled())
-                        break;
-                }
+                if (!parseOSM(File, theHandler, dlg))
+                    return false;
             }
             Resolution[i]->setLastUpdated(Feature::OSMServer);
         }
@@ -445,11 +459,6 @@
 
 bool importOSM(QWidget* aParent, QIODevice& File, Document* theDocument, Layer* theLayer, Downloader* theDownloader)
 {
-    QDomDocument DomDoc;
-    QString ErrorStr;
-    /* int ErrorLine; */
-    /* int ErrorColumn; */
-
     QProgressDialog* dlg = NULL;
     QProgressBar* Bar = NULL;
     QLabel* Lbl = NULL;
@@ -476,32 +485,20 @@
 
     OSMHandler theHandler(theDocument,theLayer,conflictLayer);
 
-    QXmlSimpleReader xmlReader;
-    xmlReader.setContentHandler(&theHandler);
-    QXmlInputSource source;
-    QByteArray buf(File.read(10240));
-    source.setData(buf);
-    xmlReader.parse(&source,true);
     if (Bar) {
         Bar->setMaximum(File.size());
-        Bar->setValue(Bar->value()+buf.size());
-    }
-
-    while (!File.atEnd())
-    {
-        QByteArray buf(File.read(20480));
-        source.setData(buf);
-        xmlReader.parseContinue();
-        if (Bar)
-            Bar->setValue(Bar->value()+buf.size());
-        qApp->processEvents();
-        if (dlg && dlg->wasCanceled())
-            break;
-    }
+        Bar->setValue(File.pos());
+    }
+    const bool parseOK = parseOSM(File, theHandler, dlg, Bar);
 
     bool WasCanceled = false;
     if (dlg)
         WasCanceled = dlg->wasCanceled();
+    if (!parseOK && !WasCanceled) {
+        theDocument->remove(conflictLayer);
+        delete conflictLayer;
+        return false;
+    }
     if (!WasCanceled && M_PREFS->getResolveRelations())
         WasCanceled = !resolveNotYetDownloaded(aParent,theDocument,theLayer,theDownloader);
     if (!WasCanceled && M_PREFS->getDeleteIncompleteRelations())
