# Common Poppler provider

The common recipe pins [Poppler 26.12.0](https://poppler.freedesktop.org/).
It requires a C++23 compiler. The core library uses
SONAME 167. The split C++, Qt and header packages use the same source release.

Brotli stream decoding and HarfBuzz font subsetting use the common Ports
providers. GLib, GObject introspection, NSS and GPGME++ remain enabled.
The GPGME++ 2.2.0 recipe requires GPGME 2.2.0. NSS and NSPR use their shared
current recipes. The mutex initialization repair is part of this upstream
release, so the earlier backport is removed.

The existing cross scanner uses native GLib tools and the SDK target query
executor. `tests/gi-paths.sh` checks real pkgsrc metadata and the upstream
CMake introspection rule with scanner fixtures. It checks native selection,
compiler wrappers and literal sysroot path rewriting. Its output describes
the fixture scope. Ordinary package, real target GType queries and installed
PDF printing require separate acceptance.

For a Clang SDK with sysroot-bound tools, set `POPPLER_TEST_PREPARE_ALIAS`
to an executable that runs the Ports `prepare-tools.py` command for the
selected compiler, target and runtime. The test passes the sysroot alias
as argument 1 and the new tools directory as argument 2. Use those paths
for `--sysroot` and the positional `NEW_TOOLDIR` argument. Use the same
runtime and base inputs as the cross build.
