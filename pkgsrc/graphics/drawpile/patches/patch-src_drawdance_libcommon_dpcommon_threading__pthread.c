$NetBSD$

Expose NetBSD sysconf extensions before system headers.  Drawpile asks for
_SC_NPROCESSORS_ONLN, which is available under _NETBSD_SOURCE.

--- src/drawdance/libcommon/dpcommon/threading_pthread.c.orig
+++ src/drawdance/libcommon/dpcommon/threading_pthread.c
@@ -19,6 +19,10 @@
  * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
  * SOFTWARE.
  */
+#if defined(__NetBSD__) && !defined(_NETBSD_SOURCE)
+#define _NETBSD_SOURCE
+#endif
+
 #include "atomic.h"
 #include "common.h"
 #include "conversions.h"
