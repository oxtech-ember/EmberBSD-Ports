$NetBSD$

--- io/private/las/ChunkInfo.hpp.orig
+++ io/private/las/ChunkInfo.hpp
@@ -68,12 +68,20 @@
                 " found in LAZ chunk table.");
 
         if (numChunks)
-            m_chunks = lazperf::decompress_chunk_table(stream, numChunks,
-                lazperf::laz_vlr::variableChunks(chunkSize));
+        {
+            lazperf::InputCb input = [&stream](unsigned char *buf, size_t size) {
+                stream.read(reinterpret_cast<char *>(buf),
+                    static_cast<std::streamsize>(size));
+                if (stream.gcount() != static_cast<std::streamsize>(size))
+                    throw pdal_error("Unexpected end of file in LAZ chunk table.");
+            };
+            m_chunks = lazperf::decompress_chunk_table(input, numChunks,
+                chunkSize == lazperf::VariableChunkSize);
+        }
 
         // If the chunk size is fixed, set the counts to the chunk size since
         // they aren't stored in the chunk table.
-        if (!lazperf::laz_vlr::variableChunks(chunkSize))
+        if (chunkSize != lazperf::VariableChunkSize)
         {
             uint64_t remaining = m_numPoints;
             for (lazperf::chunk& chunk : m_chunks)
