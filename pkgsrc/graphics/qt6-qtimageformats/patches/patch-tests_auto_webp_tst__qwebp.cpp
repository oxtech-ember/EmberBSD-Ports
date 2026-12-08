$NetBSD$

# Origin: EmberBSD (AI-assisted).
Test a valid 38-byte lossless WebP and a truncated RIFF header.

--- tests/auto/webp/tst_qwebp.cpp.orig
+++ tests/auto/webp/tst_qwebp.cpp
@@ -13,6 +13,7 @@
     void initTestCase();
     void readImage_data();
     void readImage();
+    void readShortLossless();
     void readAnimation_data();
     void readAnimation();
     void writeImage_data();
@@ -56,6 +57,16 @@
     QVERIFY2(!image.isNull(), qPrintable(reader.errorString()));
     QCOMPARE(image.size(), size);
     QCOMPARE(image.hasAlphaChannel(), alpha);
+}
+
+void tst_qwebp::readShortLossless()
+{
+    const QByteArray data = QByteArray::fromHex(
+            "524946461e000000574542505650384c110000002f038000000750914674a6ff8188e87f0000");
+    const QImage image = QImage::fromData(data, "webp");
+    QCOMPARE(image.size(), QSize(4, 3));
+    QCOMPARE(image.pixel(2, 1), qRgb(0x11, 0x22, 0x33));
+    QVERIFY(QImage::fromData(data.first(11), "webp").isNull());
 }
 
 void tst_qwebp::readAnimation_data()
