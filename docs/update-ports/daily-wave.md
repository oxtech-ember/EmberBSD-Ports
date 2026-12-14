# Daily upstream wave

Build the active profile against the current Ports main in one daily wave.

## Daily upstream wave

Upstream releases enter Ports as recipe updates, one atomic commit per
package, at any time of the day. A single update does not build its
consumers. Once a day one wave builds the current main for the package list
of the active profile:

1. Pull Ports and the SDK, and prepare the pkgsrc export stage of that commit.
2. Run `scripts/cross-bulk.sh order`, `fetch` and `build` for the profile
   list with one new state directory for the wave.
3. Check `STATE/reuse` for local and signed archive hits. A miss builds
   the package. Provider interfaces, static libraries and build tools
   determine which consumers need new archives.
4. Report the local hits, signed hits, builds and updates.
   Repair a failure in the shared recipe before the next wave.

Use `build` to create archives. It installs only prerequisites that other nodes need.
Use `selected-build` to install the requested packages and their dependencies.
For an urgent fix, install the selected package now. The next wave checks its consumers.

## Checks and limits

The libzip consumer `textproc/ebook-tools` uses CMake on the build host.
Its common-profile recipe removes a redundant target CMake buildlink.
The source only links libzip and libxml2; `devel/cmake/build.mk` still owns
the native generator. Check this boundary against an unchanged pkgsrc export:

```sh
python3 profiles/common-build-tools/tests/ebook-tools-cmake.py \
  --pkgsrc /absolute/baseline-pkgsrc --makeconf /absolute/cross.mk.conf \
  --bmake /absolute/host/bin/bmake --work /absolute/new-check-directory
```

This check evaluates real dependencies before and after the recipe patch.
It does not compile ebook-tools or establish target execution.

```sh
EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK \
  python3 scripts/tests/test_export_build_graph.py
```

Subprocess regressions cover native/cross roles, host context variants, native
constraint failures, shared includes, package and local patches, input pins,
cycles, and bounded traversal. A real native bmake/pkg_admin smoke exports the
four-package digest, mktools, cwrappers, and libnbcompat closure on Darwin.
Real cross metadata confirms the target digest and native tool transitions;
the inspected prepared closure stops at the GCC16 provider prerequisite above.
A complete real cross graph and package build are not yet accepted by these checks.

The tool supports the selected configuration and its native package path choices.
It does not enumerate pbulk multi-version combinations, search alternate providers,
or model source-generated host tools absent from pkgsrc dependency metadata.
Such tools need explicit producer input receipts. Metadata evaluation can run
pkgsrc parse-time probes; use a trusted prepared tree. No build target is invoked.
