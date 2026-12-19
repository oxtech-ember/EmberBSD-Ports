# Perl cross-build inputs and Configure capture

Prepare the pinned recipe and target-measured Configure answers.

## Reproducible inputs

The recipe retains pkgsrc `fff4deb639a1a640476203c80f752fb77b6cb14b` authorship,
licences and portability patches, including its two upstream regexp fixes.
The original CPAN archive and both patch URLs/SHA256 are in
[the common manifest](../../sources.tsv). The recipe owns all additional changes;
there is no second patch series to apply after export.

Prepare the [common cross configuration](../README.md) and a fork-provenance
[sysroot](../sysroot.md) with GCC 16.2. Build and install the same Perl 5.44.0
recipe natively on macOS first. Its package installs `miniperl` and the native
C `generate_uudmap` helper under
`${TOOLBASE}/libexec/perl5/5.44.0/`. The cross recipe selects both by default
from the native prefix and package version. A full host Perl 5.44 is also
needed for build scripts. Add to private MAKECONF:

```make
EMBERBSD_CROSS_BUILD_PERL=/absolute/host/bin/perl
EMBERBSD_PERL_HOST_PYTHON=/absolute/native/python3
```

The two `EMBERBSD_PERL_HOST_*` paths may still be overridden explicitly; the
miniperl and full host Perl must report version 5.44.0. These are build-host
tools only. No target address, account or SSH tool is needed.

## Stored Configure answers

Perl's Configure must run its feature probes on the target. They were run once
per platform on a real target, and the resulting `config.sh` is stored in
`pkgsrc/lang/perl5/files/config/${MACHINE_PLATFORM}.sh`. Every build-specific path
in it is an `@NAME@` placeholder (`WRKSRC`, `WRKDIR`, `SYSROOT`, `TOOLDIR`,
`TOOLBASE`, `HOST_MINIPERL`, `HOST_GENERATE`, `CROSS_BUILD_PERL`). Build-host
identity, configuration time and the probe target's address are removed.
The probe runner variables name `Cross/no-target`, which only reports an error.

For a cross build, `do-configure` fills the placeholders with the current
paths ([config-template.py](../../../../pkgsrc/lang/perl5/files/config-template.py)
`fill`), runs `Configure -S` to extract the `.SH` files from those answers and
then `make depend`. No core Configure probe executes and no SSH or SCP is started.

Time::HiRes performs separate feature probes when its Makefile is generated.
The cross recipe uses upstream `TIME_HIRES_DONT_RUN_PROBES=1`: the selected
target compiler must still compile and link each probe against the target
sysroot, but target binaries are not executed on the build host. Native builds
retain upstream runtime probing. After a cross-build change, run
`tests/perl-time-hires.pl` with the installed target Perl to check the monotonic
clock used by bounded process supervision.

The second line of each stored file names the recipe it was measured with:

```text
# pkgsrc recipe: perl-5.44.0 PKG_OPTIONS=perl-64bitauto,threads
```

The recipe refuses to build when the platform has no stored file or when the
recorded `DISTNAME` or sorted `PKG_OPTIONS` differ from the current build. Both
reasons appear in `PKG_FAIL_REASON` and point to this document.

| Platform | Measured on |
| --- | --- |
| `NetBSD-11.0-aarch64` | EmberBSD AArch64 board, Perl 5.44.0, 2026-10-29 |
| `NetBSD-11.0-x86_64` | EmberBSD amd64 laptop (Ninkear), Perl 5.44.0, 2026-10-30 |
| `NetBSD-11.99.11-x86_64` | EmberBSD amd64 build server, target base chroot, Perl 5.44.0, 2026-12-19 |

### Capturing a new platform or Perl version

Capture again for each new `MACHINE_PLATFORM`, Perl version or option set.
This is the only step that uses a target. Add to a separate private MAKECONF:

```make
EMBERBSD_PERL_CAPTURE_CONFIG=yes
EMBERBSD_PERL_SSH=/absolute/host/ssh
EMBERBSD_PERL_SCP=/absolute/host/scp
# Optional dedicated configuration, e.g. for a disposable VM:
EMBERBSD_PERL_SSH_CONFIG=/absolute/private/ssh-config
EMBERBSD_PERL_TARGET_PORT=22 # or the selected VM forwarded port
EMBERBSD_PERL_TARGET_HOST=private-ssh-alias
EMBERBSD_PERL_TARGET_USER=build-user
EMBERBSD_PERL_TARGET_DIR=/absolute/private-probe-directory
```

Run `bmake configure` in `lang/perl5`. Configure then runs every probe on the
target, and post-configure writes the normalized template to
`${WRKDIR}/${MACHINE_PLATFORM}.sh` (`config-template.py capture`). Capture
refuses output that still contains a build-host path. Review it, copy it to
`files/config/`, add the platform to the table above and run the
[stored-config regression](../../tests/perl-stored-config.py).

Use a connected target, an existing SSH account and a new private probe
location. Configure compiles each probe with the target compiler on the host.
Its runner copies executables, dynamic libraries and text fixtures to that
location. It runs small shell fixtures there, but no compiler on the target.
Keep SSH credentials and connection configuration outside Git.

The recipe's Python standard-library transport uses SSH BatchMode, a ten-second
connection timeout and a sixty-second deadline for each copy or run operation.
It uses legacy SCP protocol and rejects lexical path escapes. Create a fresh
private target directory and verify its parents are not symbolic links. The
transport does not provide remote filesystem isolation.
Use relative local SCP paths. They must not contain `:` or start with `-`,
including after path normalization. Ordinary `./try` and `fromtry.out` paths
remain valid. The transport rejects unsafe operands before it starts SCP.
A failed copy prevents execution of the probe. A transport failure leaves
`Cross/transport-failed`; later transport calls and the pkgsrc post-configure
check reject that run. Inspect the Configure log and correct the failure before
starting a fresh configure. An ordinary probe's nonzero exit status remains a
feature result. SSH status 255 and timeouts conservatively invalidate the run.
A client timeout does not certify that a remote process has exited. Inspect any
remaining probes before reusing the target directory.

The nonblocking-I/O shell fixture uses target-relative executable paths and
copies its output files back before Configure reads them. It does not embed
the build-host runner path in a script executed on the target.
