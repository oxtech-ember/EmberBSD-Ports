# MCAP C++ source provenance

MCAP C++ 2.2.0 is the latest C++ release checked on 2026-12-12. Its independent
release tag is `releases/cpp/v2.2.0`, resolving to
`9b4d3e36c7f7742541df33e0cff35c95de6af2a1`. The tag, archive URL and SHA256
are recorded in `files/SOURCE` and `distinfo`.

The C++ library is MIT licensed and header-only. The package preserves the
upstream license and headers. Its local CMake and pkg-config files expose the
header target and shared common LZ4/Zstandard providers; no implementation
source is changed. MCAP 2.2 changes timestamp-range APIs and chunk behavior;
the installed consumer regression uses the new range setters and checks
recording, indexing, compression and malformed input.

The local package metadata and regression are EmberBSD work, AI-assisted, and
MIT licensed. No patch has been submitted to or accepted by upstream.
