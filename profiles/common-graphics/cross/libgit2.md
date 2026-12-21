# Git dependencies for KiCad and Kup

Use [devel/libgit2](../../../pkgsrc/devel/libgit2/Makefile) for both applications.
The recipe selects the shared Git xdiff sources, HTTP parser, PCRE2, libssh2,
zlib and OpenSSL. KiCad also needs the Git commands from `devel/git-base`.

When the libgit2 ABI changes, rebuild both applications. Use the target
`libgit2.pc` with `PKG_CONFIG_SYSROOT_DIR` set to the target sysroot. Link a
consumer that calls `git_libgit2_init()`. Check the target architecture and
the required shared library in each binary. Run the consumer on the target.

The pkgsrc profile's cross-only Makefile adjustment makes Git select
`${OPSYS}` (`NetBSD`) instead of inferring Linux from the build host. This
prevents Git from enabling Linux-only `sys/sysinfo.h`. It also omits the
target `sh:run` tool dependency during cross builds: the build uses the host
shell supplied by `devel/git/Makefile.common`, while NetBSD provides `/bin/sh`
at runtime. Native builds retain the original `sh:run` declaration. The full
common-graphics export test applies this adjustment to its pinned pkgsrc
snapshot.
