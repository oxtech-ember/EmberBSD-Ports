# Origin: EmberBSD (AI-assisted).

Use the same cryptographic random provider as the Thread stack.
Propagate API errors through the existing failure path.

--- src/border_agent/border_agent.cpp.orig
+++ src/border_agent/border_agent.cpp
@@ -52,6 +52,7 @@
 
 #include <openthread/border_agent.h>
 #include <openthread/border_routing.h>
+#include <openthread/random_crypto.h>
 #include <openthread/thread.h>
 #include <openthread/thread_ftd.h>
 #include <openthread/verhoeff_checksum.h>
@@ -68,7 +69,6 @@
 #include "common/logging.hpp"
 #include "common/tlv.hpp"
 #include "common/types.hpp"
-#include "utils/csprng.hpp"
 #include "utils/hex.hpp"
 
 #if OTBR_ENABLE_BORDER_AGENT_MESHCOP_SERVICE
@@ -113,7 +113,7 @@
     {
         while (true)
         {
-            SuccessOrExit(Csprng::GetInstance().RandomGet(candidateBuffer, 1), error = OTBR_ERROR_ABORTED);
+            SuccessOrExit(otRandomCryptoFillBuffer(candidateBuffer, sizeof(candidateBuffer)), error = OTBR_ERROR_ABORTED);
             // Generates a random number in the range [0, 9] with equal probability.
             if (candidateBuffer[0] < 250)
             {
