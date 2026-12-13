# Cross package recovery checks

## Cached file-check recovery

The common export makes each file-check result depend on its output directory.
`error-clean` can remove `.error` while the before/after file lists remain cached.
The check then recreates that directory through the existing pkgsrc target.
File, prefix, configuration-directory and variable-data checks remain enabled.

Run this check from the repository root:

```sh
BMAKE=/absolute/bmake sh profiles/common-build-tools/tests/check-error-dir.sh \
    /absolute/unpatched-pkgsrc /absolute/new-results
```

The regression uses real pkgsrc make fragments. It reproduces the original
failure, accepts a valid payload and rejects five invalid payloads.
It also checks all four direct writer targets and preserves the build cookie.

## Stale package records

A reused work directory can keep the PLIST and `+BUILD_INFO` of an earlier version.
The cross ELF check also resolved a missing object through the sysroot.
Then the new package kept `PROVIDES` entries for libraries it did not install.
The common export generates the PLIST and package metadata again for each install.
Each listed object must exist in `DESTDIR`.
Each `PROVIDES` entry must be in the PLIST and must exist in `DESTDIR`.

Run this check from the repository root:

```sh
BMAKE=/absolute/bmake sh profiles/common-build-tools/tests/stale-metadata.sh \
    /absolute/unpatched-pkgsrc /absolute/new-results
```

The regression uses real pkgsrc make fragments. It reproduces the sysroot fallback,
checks the install target order and checks four `PROVIDES` cases.

The ncurses 6.6 export inventories both regular terminfo files and symbolic
aliases. A native `tic` can use relative symbolic links during a cross install.
The original recipe lists only regular files, so normal `check-files` rejects
those installed aliases. The patch does not follow links or change `tic`.

Run the regression against an unpatched ncurses recipe and an actual installed
stage. It copies the stage into new private directories and invokes the normal
`post-install`, `plist` and `check-files` targets:

```sh
BMAKE=/absolute/host/bin/bmake ruby profiles/common-build-tools/tests/ncurses-terminfo.rb \
    /absolute/prepared-pkgsrc /absolute/cross.mk.conf \
    /absolute/ncurses-work/.destdir /absolute/new-terminfo-results
```

The AArch64 stage checked on 2026-10-18 contains 1861 regular entries and 1038
aliases. The original check rejects exactly those aliases; the patched check
accepts all 2899 entries. Extra-file and missing-alias controls still fail.
The test verifies that input aliases resolve within the staged database.
This is a packing-list check, not package installation or target execution.

The cross profile exports `LC_ALL=C` and selects `gsort` from the native prefix.
pkgsrc passes `TOOLS_SORT` as one executable to its libtool PLIST expander.
An `env` command in the tool path drops shared and static library entries.
This check exercises the actual PLIST target under a non-C caller locale:

```sh
BMAKE=/absolute/host/bin/bmake ruby profiles/common-build-tools/tests/cross-sort.rb \
    /absolute/prepared-pkgsrc /absolute/cross.mk.conf /absolute/new-sort-results
```

Its staged files test PLIST processing; they are not target ELF evidence.
