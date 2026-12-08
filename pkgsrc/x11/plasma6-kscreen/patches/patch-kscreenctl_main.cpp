$NetBSD$

Pass each UTF-8 byte as an unsigned char to isspace. The NetBSD ctype
implementation aborts when the help text contains a negative char value.

--- kscreenctl/main.cpp.orig
+++ kscreenctl/main.cpp
@@ -5,6 +5,8 @@
 */
 
 #include <QGuiApplication>
+
+#include <cctype>
 
 #include "command.h"
 
@@ -64,10 +66,10 @@
         m_cursor += (character & 0xc0) != 0x80;
 
         if (m_maxRight && m_cursor >= m_maxRight) {
-            if (std::isspace(m_buffer.back())) {
+            if (std::isspace(static_cast<unsigned char>(m_buffer.back()))) {
                 int_type lastChar = -1;
                 for (size_t i = 0; i < m_buffer.size(); ++i) {
-                    if (!std::isspace(m_buffer[i])) {
+                    if (!std::isspace(static_cast<unsigned char>(m_buffer[i]))) {
                         lastChar = i;
                     }
                 }
