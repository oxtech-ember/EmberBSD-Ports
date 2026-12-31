$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/subwindows/decoder_selector/model.cpp.orig
+++ pv/subwindows/decoder_selector/model.cpp
@@ -134,7 +134,7 @@
 Qt::ItemFlags DecoderCollectionModel::flags(const QModelIndex& index) const
 {
 	if (!index.isValid())
-		return nullptr;
+		return Qt::ItemFlags{};
 
 	return Qt::ItemIsEnabled | Qt::ItemIsSelectable;
 }
