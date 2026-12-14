# Validate the Perl cross build

Run the focused source checks and the bounded installed acceptance scenario.

## Checks

The stored-config regression checks every stored file for neutral values and
its recipe identity, the capture/fill round trip, and refusal of unmapped
host paths and unknown placeholders. With `--bmake`, it also evaluates the
recipe: a cross build has no target requirement, a missing platform file or
identity mismatch fails with an explicit reason, and capture still requires
the target settings:

```sh
python3 profiles/common-build-tools/tests/perl-stored-config.py \
    --bmake /absolute/cross-bmake-wrapper -v
```

The transport regression uses fake process results and makes no SSH connection:

```sh
python3 profiles/common-build-tools/tests/perl-probe-transport.py \
    --configure /absolute/patched-perl/Configure -v
```

It checks failed-copy admission, SSH failure, timeout, sticky failure state,
path scope, fixture transfer and preservation of a genuine probe failure.
It also executes the actual generated wrappers and both native/cross branches
of the patched nonblocking-I/O shell fixture.


The [metadata regression](../../tests/perl-target-config.sh) uses the real configured
source and upstream `configpm`. It checks the installed Config API, ABI macros,
unchanged source files and rejection of existing output or unknown host paths:

```sh
sh profiles/common-build-tools/tests/perl-target-config.sh \
    /absolute/configured-perl-source /absolute/sysroot \
    /absolute/host/bin/perl /absolute/new-metadata-test
```

For installed acceptance, extract these unchanged files from the verified
original Perl archive into a separate test tree, retaining their directories:

- `ext/Errno/t/Errno.t`
- `dist/threads/t/basic.t`
- `dist/IO/t/io_xs.t`
- `cpan/JSON-PP/t/001_utf8.t`
- `dist/Time-HiRes/t/usleep.t` and `dist/Time-HiRes/t/Watchdog.pm`

Copy the [runtime runner](../run-perl-tests.sh), test tree and
[XS consumer](../../tests/perl-xs) to the device. After installing the complete
package with ordinary pkg_add, execute:

```sh
sh /absolute/run-perl-tests.sh /absolute/upstream-tests /absolute/new-runtime-check
sh /absolute/perl-xs/run.sh /absolute/new-xs-check
```

The runner checks installed Config, Encode and SHA XS loading, then 74 upstream
assertions. It records executable/test hashes, dynamic libraries and unchanged boot time.
The XS consumer builds through installed ExtUtils::MakeMaker and CORE headers;
four assertions check integer width, dynamic loading and exception propagation.
This is a small acceptance consumer, not a native package build.

## Current boundary

On 2026-10-12 a clean macOS cross build of `perl-5.44.0nb3` passed normal
manifest, interpreter, permissions, PIE, RELRO, RPATH and work-reference checks.
It was imported into the common sysroot. Package SHA256:
`2b7f5c00ac5cbfc04429b442c2f9b7f9f640469cc9b4e2aefb2321fc2a01a9f6`.
The complete metadata regression also passed against that clean source.
The [Errno regression](../../tests/perl-errno-generator.sh) executes the upstream
subroutine with the real cross GCC and the nested target cdefs header. It also
rejects a compiler returning partial definitions and exit 3. Both cases detect
the original source and pass with the port's patch.

The final nb3 package passed all 74 upstream assertions and four installed
XS-consumer assertions on CM5. Encode UTF-8 and Digest::SHA checks also passed.
The board kept the same boot time. Its installed interpreter SHA256 is
`e98145fa7c9e78ba4782f52c46302e3a07bbeaa7ecf8963694d8201efaddeb71`. The complete upstream Perl suite,
Valgrind and the complete QtTools/Plasma consumers remain unaccepted.
