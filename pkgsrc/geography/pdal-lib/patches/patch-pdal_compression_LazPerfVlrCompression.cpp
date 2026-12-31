$NetBSD$

--- pdal/compression/LazPerfVlrCompression.cpp.orig
+++ pdal/compression/LazPerfVlrCompression.cpp
@@ -229,11 +229,11 @@
 
         if (numChunks)
             m_chunks = lazperf::decompress_chunk_table(m_fileStream.cb(), numChunks,
-                m_vlr.variableChunks());
+                m_vlr.chunk_size == lazperf::VariableChunkSize);
 
         // If the chunk size is fixed, set the counts to the chunk size since
         // they aren't stored in the chunk table..
-        if (!m_vlr.variableChunks())
+        if (m_vlr.chunk_size != lazperf::VariableChunkSize)
         {
             uint64_t remaining = m_pointCount;
             for (lazperf::chunk& chunk : m_chunks)
