$NetBSD$

Add the copy and validation methods from Google SentencePiece v0.2.3,
third_party/darts_clone/darts.h (darts-clone 0.32h.bcr.1).
Keep the BSD-2-Clause license of Darts-clone.

--- include/darts.h.orig
+++ include/darts.h
@@ -3,4 +3,5 @@
 
 #include <cstdio>
+#include <cstring>
 #include <exception>
 #include <new>
@@ -173,4 +174,12 @@
     array_ = static_cast<const unit_type *>(ptr);
     size_ = size;
+  }
+  void copy_array(const void* ptr, std::size_t num_bytes) {
+    clear();
+    const std::size_t extra_padding = num_bytes % unit_size() == 0 ? 0 : 1;
+    size_ = num_bytes / unit_size() + extra_padding;
+    buf_ = new unit_type[size_];
+    std::memcpy(buf_, ptr, num_bytes);
+    array_ = buf_;
   }
   // array() returns a pointer to the array of units.
@@ -284,22 +293,4 @@
       std::size_t node_pos = 0) const;
 
-  // The 1st commonLongestPrefixSearch() earches for the longest key which
-  // matches a prefix of the given string, and if it exists, its value and
-  // length are set to `result'. Otherwise, the value and the length of
-  //`result' are set to -1 and 0 respectively. Note that if `length' is 0,
-  // `key' is handled as a zero-terminated string. `node_pos' works as well as
-  // in exactMatchSearch().
-  template <class U>
-  void commonLongestPrefixSearch(const key_type *key, U &result,
-      std::size_t length = 0, std::size_t node_pos = 0) const {
-    result = commonLongestPrefixSearch<U>(key, length, node_pos);
-  }
-  // The 2nd commonLongestPrefixSearch() returns a result instead of updating
-  // the 2nd argument. So, the following commonLongestPrefixSearch() has only
-  // 3 arguments.
-  template <class U>
-  inline U commonLongestPrefixSearch(const key_type *key,
-      std::size_t length = 0, std::size_t node_pos = 0) const;
-
   // In Darts-clone, a dictionary is a deterministic finite-state automaton
   // (DFA) and traverse() tests transitions on the DFA. The initial state is
@@ -316,4 +307,6 @@
       std::size_t &key_pos, std::size_t length = 0) const;
 
+  bool validate(value_type max_value_limit = -1) const;
+
  private:
   typedef Details::uchar_type uchar_type;
@@ -424,5 +417,5 @@
 template <typename A, typename B, typename T, typename C>
 int DoubleArrayImpl<A, B, T, C>::save(const char *file_name,
-    const char *mode, std::size_t offset) const {
+    const char *mode, std::size_t) const {
   if (size() == 0) {
     return -1;
@@ -441,9 +434,4 @@
 #endif
 
-  if (std::fseek(file, offset, SEEK_SET) != 0) {
-    std::fclose(file);
-    return -1;
-  }
-
   if (std::fwrite(array_, unit_size(), size(), file) != size()) {
     std::fclose(file);
@@ -452,4 +440,31 @@
   std::fclose(file);
   return 0;
+}
+
+template <typename A, typename B, typename T, typename C>
+bool DoubleArrayImpl<A, B, T, C>::validate(value_type max_value_limit) const {
+  if (size_ == 0 || array_ == NULL) return false;
+  if (array_[0].label() != '\0' || array_[0].has_leaf() ||
+      array_[0].offset() == 0 || ((0 ^ array_[0].offset()) | 0xFF) >= size_) {
+    return false;
+  }
+  for (std::size_t i = 1; i < size_; ++i) {
+    if (array_[i].label() <= 0xFF) {
+      if (((i ^ array_[i].offset()) | 0xFF) >= size_) {
+        return false;
+      }
+      if (array_[i].has_leaf() &&
+          array_[i ^ array_[i].offset()].label() <= 0xFF) {
+        return false;
+      }
+    } else {
+      if (max_value_limit >= 0) {
+        if (array_[i].value() >= max_value_limit) {
+          return false;
+        }
+      }
+    }
+  }
+  return true;
 }
 
@@ -534,47 +549,4 @@
 
   return num_results;
-}
-
-template <typename A, typename B, typename T, typename C>
-template <typename U>
-inline U DoubleArrayImpl<A, B, T, C>::commonLongestPrefixSearch(
-    const key_type *key, std::size_t length,
-    std::size_t node_pos) const {
-  U result;
-  set_result(&result, static_cast<value_type>(-1), 0);
-
-  unit_type unit = array_[node_pos];
-  node_pos ^= unit.offset();
-  if (length != 0) {
-    for (std::size_t i = 0; i < length; ++i) {
-      node_pos ^= static_cast<uchar_type>(key[i]);
-      unit = array_[node_pos];
-      if (unit.label() != static_cast<uchar_type>(key[i])) {
-        return result;
-      }
-
-      node_pos ^= unit.offset();
-      if (unit.has_leaf()) {
-        set_result(&result, static_cast<value_type>(
-            array_[node_pos].value()), i + 1);
-      }
-    }
-  } else {
-    for ( ; key[length] != '\0'; ++length) {
-      node_pos ^= static_cast<uchar_type>(key[length]);
-      unit = array_[node_pos];
-      if (unit.label() != static_cast<uchar_type>(key[length])) {
-        return result;
-      }
-
-      node_pos ^= unit.offset();
-      if (unit.has_leaf()) {
-        set_result(&result, static_cast<value_type>(
-            array_[node_pos].value()), length + 1);
-      }
-    }
-  }
-
-  return result;
 }
 
@@ -1524,10 +1496,10 @@
 
  private:
-  enum { BLOCK_SIZE = 256 };
-  enum { NUM_EXTRA_BLOCKS = 16 };
-  enum { NUM_EXTRAS = BLOCK_SIZE * NUM_EXTRA_BLOCKS };
-
-  enum { UPPER_MASK = 0xFF << 21 };
-  enum { LOWER_MASK = 0xFF };
+  static constexpr int BLOCK_SIZE = 256;
+  static constexpr int NUM_EXTRA_BLOCKS = 16;
+  static constexpr int NUM_EXTRAS = BLOCK_SIZE * NUM_EXTRA_BLOCKS;
+
+  static constexpr int  UPPER_MASK = 0xFF << 21;
+  static constexpr int  LOWER_MASK = 0xFF;
 
   typedef DoubleArrayBuilderUnit unit_type;
