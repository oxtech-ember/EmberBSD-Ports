# Shell profiles

The selected optional shells are **dash**, **mksh** and **zsh**. dash serves
lightweight POSIX scripts, mksh serves interactive device profiles, and zsh
serves desktop interactive profiles. The base `/bin/sh`, root login shell
and boot scripts keep their existing roles.

Ports are checked one shell at a time, with the common GCC16 compiler and
current shared dependencies. Host controls and EmberBSD acceptance have
separate evidence.

| Shell | Recipe | Current evidence |
| --- | --- | --- |
| dash | [pkgsrc recipe](../../pkgsrc/shells/dash) | [GCC16 control, libedit and source repairs](dash.md) |
| mksh | [pkgsrc recipe](../../pkgsrc/shells/mksh) | [GCC16 control, upstream suite and allocation/arithmetic repairs](mksh.md) |
| zsh | [pkgsrc recipe](../../pkgsrc/shells/zsh) | Separate current-dependency control pending |

The release manifests contain original URLs and SHA256 values. dash's
release archive from the pkgsrc distfile mirror also matches the original
SHA512 in pinned pkgsrc. A Git snapshot of the same tag has different archive
bytes and is not substituted for the release distfile.

## Prepare packages

Initialize the pinned pkgsrc submodule, then prepare the standard export:

```sh
git submodule update --init --depth 1 upstream/pkgsrc
# Provide a verified source-data export at /absolute/new-pkgsrc. See the root README.
```

The export has `EMBERBSD-SHELLS-MK.CONF` from [mk.conf](mk.conf). It includes the shared GCC 16.2 selection, current Libtool 2.6.2 and
Automake 1.19, dash patches, and libedit 20260512-3.1 with ncurses 6.6.
It replaces the pinned mksh R59b recipe with the current R59c recipe and
source repairs. mksh tests use current Perl 5.44.0 and GNU ed 1.22.6.
Perl uses the shared common-build-tools recipe and its target portability repairs.
It replaces the existing dependency recipe instead of adding an older
parallel provider. The other host tools remain current in the pinned tree:
Autoconf 2.73, M4 1.4.21 and Perl 5.44.0.

On an appropriately prepared EmberBSD package build host:

```sh
cd /absolute/new-pkgsrc/shells/dash
bmake MAKECONF=/absolute/new-pkgsrc/EMBERBSD-SHELLS-MK.CONF package
```

This command describes the target package path. The Linux control builds
recorded here do not establish that package creation, installation or
removal has completed on EmberBSD. Do not replace a system or root shell
as part of a control build.

## Licenses

Preserve upstream licenses and attribution. The pinned dash recipe declares
`modified-bsd AND gnu-gpl-v2`; the profile is not uniformly permissive.
Optional zsh-completions and zsh-autosuggestions retain their own licenses.
The source patch headers identify local AI-assisted adaptations and their
upstream submission status.
