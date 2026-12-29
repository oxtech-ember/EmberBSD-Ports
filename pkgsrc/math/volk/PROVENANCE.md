# VOLK provenance

This recipe uses the official VOLK 3.3.0 release archive from the GNU Radio
GitHub repository. The archive hash matches current NetBSD pkgsrc. The upstream
`gnu-gpl-v3` license is installed as `share/licenses/volk/COPYING`.

The recipe retains the three NetBSD pkgsrc patches and their original CVS IDs:
the C/C++ math-header fix, the NetBSD complex-header fix, and the `fmt/format.h`
include required by fmt 12.2.1. The shared Ports `textproc/fmtlib` package is
used instead of VOLK's FetchContent fallback. CPU detection is disabled because
the bundled cpu_features backends do not provide NetBSD/AArch64 detection;
upstream's baseline AArch64 NEON dispatch remains enabled. The optional ORC,
upstream QA suite, profiling and Python module tool are disabled. Python and
Mako are host-side generator tools only.
