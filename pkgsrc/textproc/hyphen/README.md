# Hyphen

This common recipe selects the Hyphen release. The [Makefile](Makefile) and
[distinfo](distinfo) are the version and source-integrity records.
The recipe retains the NetBSD pkgsrc attribution and upstream licenses.
It applies no C implementation patch. The API floor remains 2.8.6.
The package ABI follows the selected recipe for native and cross consumers.
Upstream adds `hnj_hyphen_load_data` and retains SONAME `libhyphen.so.0`.

Native dictionary generation uses host Gawk, patch and Perl.
The native package retains `substrings.pl` and its Perl runtime dependency.
The cross package retains its existing library and dictionary payload without
that script. A full target Perl helper role remains separate work.
Run `bmake test` for the 37 upstream fixtures. They need Bash and the built
`example` program. Cross fixtures need a target runner; package creation does
not establish test or target execution. Memory and consumer checks are separate.
