--- src/ImportExport/ImportOSM.h.orig
+++ src/ImportExport/ImportOSM.h
@@ -13,24 +13,24 @@
 class QString;
 class QWidget;
 
-#include <QXmlDefaultHandler>
+#include <QXmlStreamReader>
 #include <QSet>
 
-class OSMHandler : public QXmlDefaultHandler
+class OSMHandler
 {
 public:
     OSMHandler(Document* aDoc, Layer* aLayer, Layer* aConflict);
 
-    virtual bool startElement ( const QString & namespaceURI, const QString & localName, const QString & qName, const QXmlAttributes & atts );
-    virtual bool endElement ( const QString & namespaceURI, const QString & localName, const QString & qName );
+    void startElement(const QString& qName, const QXmlStreamAttributes& atts);
+    void endElement(const QString& qName);
 
 private:
-    void parseNode(const QXmlAttributes & atts);
-    void parseTag(const QXmlAttributes & atts);
-    void parseWay(const QXmlAttributes & atts);
-    void parseNd(const QXmlAttributes & atts);
-    void parseMember(const QXmlAttributes & atts);
-    void parseRelation(const QXmlAttributes& atts);
+    void parseNode(const QXmlStreamAttributes& atts);
+    void parseTag(const QXmlStreamAttributes& atts);
+    void parseWay(const QXmlStreamAttributes& atts);
+    void parseNd(const QXmlStreamAttributes& atts);
+    void parseMember(const QXmlStreamAttributes& atts);
+    void parseRelation(const QXmlStreamAttributes& atts);
 
     Document* theDocument;
     Layer* theLayer;
