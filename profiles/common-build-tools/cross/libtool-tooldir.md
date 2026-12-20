# Cross libtool in an OS TOOLDIR

`prepare-libtool.py` composes the selected cross tools, reads the common
pkgsrc recipe from the export stage and builds its `cross/cross-libtool-base` package. The package is
installed with its own package database inside the selected OS TOOLDIR. Its
ordinary native build dependencies use the selected native Ports prefix and
its package database. By default that database is the one
`pkg_admin config-var PKG_DBDIR` reports. That answer is compiled into
pkg_install and is not relocated when the prefix moves; a missing
`etc/pkg_install.conf` in the current prefix does not change it. Pass
`--native-makeconf FILE` to select the database from the same host query the
SDK uses, instead of rewriting the shared prefix or the compiled configuration:

```
bmake -C PKGSRC/pkgtools/pkg_install USE_CROSS_COMPILE=no MAKECONF=FILE \
  show-vars VARNAMES=PREFIX PKG_DBDIR
```

That query's `PATH` is the host prefix `bin` and `sbin`, then
`/usr/bin:/bin:/usr/sbin:/sbin`. The SDK's own show-vars call sets `PATH` to
the host prefix tool directories only. Those directories provide `gsed`, not
`sed`, and do not provide `echo`. The pkgsrc platform tool makefile runs the
system `sed` and `echo` while bmake reads it, so the system directories follow
the prefix. `PKG_DBDIR` and `HOST_PKG_DBDIR` are still removed. The later
`depends` and package steps use those same system directories after `bin`,
`gnu/bin`, and `sbin`. `pkg_admin config-var` keeps the prefix `bin` and
`sbin` only; that command does not run bmake.

`PREFIX` must be the selected host prefix. `PKG_DBDIR` must be a real
directory, not a symlink, outside the target sysroot. Every `@cwd` line in
every installed `+CONTENTS` must name that host prefix. A plist may repeat
that same prefix; a later `@cwd` that names any other path is refused, as is
a trailing space. The target sysroot database and a database from another
prefix are refused. The producer verifies the export stage before the query.
`--pkgsrc-export` is the stage directory; the query uses the inner `pkgsrc`
tree from its receipt, not the stage directory itself. The selected path is
locked with the host prefix before `depends`, in the same lock directory as
before (the native prefix itself unless `--lock-directory` is set). The
installed-prefix scan runs again after both locks are held and before
`pkg_add -K PKG_DBDIR -U`. The database path is not changed. Those locks
exclude other producers that take the same SDK context locks. They do not
stop a `pkg_add` that never takes the locks; the scan under the locks is the
precondition for this producer's dependency install, not exclusive control of
the database directory. Omitting `--native-makeconf` still uses the compiled
`pkg_admin` path and does not add this content scan. A prefix can keep that
database outside `var/db/pkg`.

Select the host prefix, compiler, target sysroot, OS TOOLDIR, Git, work parent,
and target explicitly. A Clang runtime stage must match the actual foundation;
without one, the selected sysroot must contain a matching installed runtime.
`--distdir` selects an existing distfiles cache; otherwise pkgsrc uses a
temporary one. Prefix and package database writes use the existing SDK context
locks. Their directory defaults to the native prefix itself, which the SDK
installer gives to the developer; its parent, such as `/opt`, can belong to
root. `--lock-directory`
selects a different shared namespace. Producers using the same prefix must use
the same lock directory.

For the RV32 C-only profile, pass `--target riscv32`,
`--c-foundation-result RESULT`, and `--c-foundation-base BASE`. The sysroot may
then be a separately installed target root while the selected C foundation
continues to supply compiler-rt and static libunwind. This route does not select
a C++ runtime.

The only pkgsrc input is the required `--pkgsrc-export DIR`, a stage made by
`scripts/pkgsrc-export-stage.py prepare ROOT --sdk-source SDK --git GIT --patch PATCH`, which
prints `ROOT/FINGERPRINT`. The fingerprint hashes the Git object ids of the
pinned `upstream/pkgsrc` gitlink and of every input that
`scripts/prepare-pkgsrc.py` reads, plus the patch tool. A Ports commit outside
those inputs keeps it. The exporter excludes `.DS_Store`, AppleDouble `._*`
entries and `__pycache__` directories; untracked or ignored copies of these
entries do not change the fingerprint. Declared inputs and source links,
including intermediate link components, cannot select them.
Other uncommitted, untracked or ignored inputs are refused.
The producer verifies the stage against the current inputs
and only reads it: work directories stay under its temporary `WRKOBJDIR`, with
no `work` links in the shared tree. Run the stage before the builds that read
it; creating it is a separate step.

The selected libtool recipe and patches are included in the context identity.

The producer reuses a compatible context identified by effective recipe,
compiler, wrapper, runtime and foundation inputs. An interrupted owned context
is recreated in place. An incompatible or foreign entry is left untouched.
After installation and package validation, the stable `TOOLDIR/bin/target-libtool`
alias selects that context. The returned `target_tools` value is that context's
`target-tools` directory, the same string its `target.mk` records as
`_EMBER_TARGET_TOOLS`. Pass that string as `EMBERBSD_CROSS_TOOLS`. The cross
profile sets `TOOLDIR` from it and requires `TOOLDIR` to equal
`_EMBER_TARGET_TOOLS`, just as `CROSS_DESTDIR` must equal `_EMBER_TARGET_SYSROOT`.
The `current` link is only the stable libtool alias. `current/target-tools`
reaches the same directory through that link, and that different spelling does
not satisfy the guard. These paths must stay within their TOOLDIR because
libtool records its compiler and tool paths.
The context also exposes `target-tools/bin/target-libtool`. When this alias is
present, the common cross profile selects it as `PKG_LIBTOOL` for target package
builds; native dependency builds retain the host libtool. `EMBERBSD_CROSS_LIBTOOL`
can name another selected target script in a cross MAKECONF.

The contexts and their compiler bindings name the sysroot only through the
`sysroot` link in the context directory, never the stage directory. Every run
points this link at its selected stage before it selects a context, while the
SDK holds the TOOLDIR for the whole run, so a reused context reaches the
current stage and renaming a stage does not force a rebuild. The real headers
and libraries the context was configured with (`lib`, `usr/include`,
`usr/lib`) remain part of its key, except for verified changes to unread regular
headers described below.

The producer enables Clang `CC_PRINT_HEADERS` for the cross-libtool configure
and package build. It stores `configure-headers.trace` and a JSON record in the
unique context. The record binds the parsed SDK header list and raw trace digest
to that context identity. On a later run, the producer first checks the active
context's configure trace and `gnu-headers.trace` from the OS GNU consumers.
It may reuse that context only when both traces are complete and every sysroot
input except `usr/include` is identical. Header inventory membership and entry
types must match. Every changed header must be a regular file, may differ in
size or content hash, and must be absent from both traces. Symlink changes,
missing traces, malformed records, incomplete tracing, and other sysroot
changes select a full new context. The first run builds a full context and records the configure dependencies.

The configure key ignores the reproducible timestamp in one ELF `sysctl.o`
member of `usr/lib/libc.a`. Apply this rule to both the current sysroot and
the verified runtime foundation. Reuse the result for identical archives.
Keep the full hash for an unknown format, ambiguous stamp or unavailable
foundation. All other bytes affect the key. The original manifests, inventory
and OS archives keep the exact bytes and digests.

In the shared defaults, comments and literal `ACCEPTABLE_LICENSES+=`
approvals do not change compiler settings. The package build still checks
licenses. Other assignments and expressions remain configure inputs.

The producer inventories the three sysroot trees on every run. Its SDK cache
can reuse a file hash only when the file's device, inode, mode, size, mtime and
ctime still match. It still walks directories and checks file types and link
text. A missing, stale or damaged cache entry causes a normal hash; cache damage
cannot make an unchecked tree ready. The context identity and runtime checks
still run after inventory collection.

The generated `target.mk` therefore records this link as both
`_EMBER_TARGET_SYSROOT` and, for a sysroot runtime, `_EMBER_TARGET_RUNTIME_ROOT`.
The cross libtool check in `mk/cwrappers.mk` accepts that one non-canonical
runtime root because it is the selected `CROSS_DESTDIR`; any other runtime root
must be its own real path, and search paths through other links stay rejected.
