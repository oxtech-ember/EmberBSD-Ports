# Shared libarchive sources

The export selects [libarchive 3.8.12](https://github.com/libarchive/libarchive/releases/tag/v3.8.12).
The library, bsdtar and the bundled build of pkg_install all use
`archivers/libarchive/files`. The pixz recipe links the shared library.
The system-library option in pkg_install uses the library from the selected
system. Updating the shared source does not change that system library.

## Updating the provider

Keep the official release archive and the digest of each import patch in
[sources.tsv](../sources.tsv). Apply the release delta in
[pkgsrc/export.conf](../../../pkgsrc/export.conf) after the pinned NetBSD import.
Keep binary test inputs and platform fixes. Update the generated Makefile.in
as well as Makefile.am for builds without maintainer mode. The five test lists
use explicit source lists so they work across supported bmake versions.

The initial NetBSD changes are
[the source import](https://github.com/NetBSD/pkgsrc/commit/f09692cc2727cf2defd37e5331aab77679b5d1e7)
and [the version change](https://github.com/NetBSD/pkgsrc/commit/fa7406b5b9db17afe08b0ab675ee45f3121b365e).
The release deltas retain the pkgsrc adaptations to the AIX spec, pack_dev,
the cpio reader and lafe_getline. Keep the local WARC, tar and test-directory
patches applicable. Bump the static pkg_install consumer when its embedded
library changes. Check each consumer in the target build graph before release.

## Checking the import

Use the pinned upstream pkgsrc source, the official archive, an SDK bmake
and an unused scratch directory. The check prepares only the four relevant
recipes and applies their prerequisite patches.

```sh
python3 profiles/common-build-tools/tests/libarchive-source.py \
  --pkgsrc "$PKGSRC_SOURCE" --archive "$DISTFILES/libarchive-3.8.12.tar.xz" \
  --bmake "$SDK/bin/bmake" --work "$WORK/libarchive-source"
```

The test checks the Git object IDs after each patch, the upstream source
and test files, and the five generated test lists with bmake.
[The metadata test](../tests/bsdtar-common-zlib.py) checks native and cross
dependency routing on the shared export. Run the
[uu regression](../tests/libarchive-uu-tar-member.sh) with the installed tool.
Package installation, upstream executable tests and the behavior of the
system-library option require separate checks.
