$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/widgets/timestampspinbox.hpp.orig
+++ pv/widgets/timestampspinbox.hpp
@@ -38,8 +38,8 @@
 	// Needed because of some strange behaviour of the Qt4 MOC that would add
 	// a reference to a 'staticMetaObject' member of 'pv::util' (the namespace)
 	// if pv::util::Timestamp is used directly in the Q_PROPERTY macros below.
-	// Didn't happen with the Qt5 MOC in this case, however others have had
-	// similar problems with Qt5: https://bugreports.qt.io/browse/QTBUG-37519
+	// Didn't happen with the newer MOC in this case, however others have had
+	// similar problems with other Qt versions: https://bugreports.qt.io/browse/QTBUG-37519
 	typedef pv::util::Timestamp Timestamp;
 
 	Q_PROPERTY(Timestamp singleStep
