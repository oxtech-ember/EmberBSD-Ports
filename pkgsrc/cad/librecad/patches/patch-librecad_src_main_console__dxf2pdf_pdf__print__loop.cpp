$NetBSD$

Use Qt 6 page size identifiers for the printer and PDF paths.

--- librecad/src/main/console_dxf2pdf/pdf_print_loop.cpp.orig
+++ librecad/src/main/console_dxf2pdf/pdf_print_loop.cpp
@@ -105,7 +105,7 @@
         RS_Document* doc;
         RS_Graphic* graphic;
         QString dxfFile;
-        QPrinter::PageSize paperSize;
+        QPageSize::PageSizeId paperSize;
     };
 
     if (!params.outDir.isEmpty()) {
@@ -229,7 +229,7 @@
     bool landscape = false;
 
     RS2::PaperFormat pf = graphic->getPaperFormat(&landscape);
-    QPrinter::PageSize paperSizeName = LC_Printing::rsToQtPaperFormat(pf);
+    QPageSize::PageSizeId paperSizeName = LC_Printing::rsToQtPaperFormat(pf);
     RS_Vector paperSize = graphic->getPaperSize();
     // QMarginsF is (left, top, right, bottom)
     QMarginsF paperMargins{graphic->getMarginLeft(),
