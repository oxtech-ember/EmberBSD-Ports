$NetBSD$

Use Qt 6 page size identifiers for the printer and PDF paths.

--- librecad/src/lib/printing/lc_printing.h.orig
+++ librecad/src/lib/printing/lc_printing.h
@@ -9,14 +9,14 @@
 
 namespace LC_Printing
 {
-    QPrinter::PageSize rsToQtPaperFormat(RS2::PaperFormat f);
+    QPageSize::PageSizeId rsToQtPaperFormat(RS2::PaperFormat f);
     /**
      * @brief toPageSize - build a QPageSize for the given paper format. Standard
      * formats keep their identity; a custom format is defined in portrait (the
      * paper size is converted from the drawing unit to millimeters), leaving the
      * orientation to setupPageLayout().
      */
-    QPageSize toPageSize(QPrinter::PageSize paperSizeName, const RS_Vector& paperSize, RS2::Unit unit);
+    QPageSize toPageSize(QPageSize::PageSizeId paperSizeName, const RS_Vector& paperSize, RS2::Unit unit);
     bool setupPageLayout(QPrinter& printer, bool landscape, const QPageSize& pageSize,
                          const QMarginsF& paperMargins);
 }
