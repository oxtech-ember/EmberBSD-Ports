# Fusion source provenance

Fusion v1.3.4 is the newest version tag in the upstream repository as checked
on 2026-12-12. The tag resolves to commit
`1c688c3e924e22b3173c4475b334a9f2cf48f551`, dated 2026-12-01. The pinned
archive URL and SHA256 are recorded in `files/SOURCE` and `distinfo`.

Fusion is MIT licensed, copyright 2021 x-io Technologies. Upstream source files
retain Seb Madgwick's author notices. The package installs the complete upstream
license. The local CMake wrapper adds shared-library installation, headers and
an exact-version `Fusion::Fusion` target because upstream has no install rules.
It does not change the algorithm or its default square-root configuration.

The wrapper and installed-consumer regression are EmberBSD work, AI-assisted,
and MIT licensed. No patch has been submitted to or accepted by upstream.
