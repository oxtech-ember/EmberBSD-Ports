$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/ForeignKeyEditorDelegate.cpp.orig
+++ src/ForeignKeyEditorDelegate.cpp
@@ -29,7 +29,7 @@
         layout->addWidget(clauseEdit);
         layout->addWidget(m_btnReset);
         layout->setSpacing(0);
-        layout->setMargin(0);
+        layout->setContentsMargins(0, 0, 0, 0);
         setLayout(layout);
 
         connect(m_btnReset, &QPushButton::clicked, this, [&]
