# Perl DTrace build input

The common Darwin bootstrap builds Perl as a host build interpreter. It selects
`PKG_OPTIONS.perl+=-dtrace` as disabled because DTrace is outside the compiler
foundation. Other builds may select the upstream option when a compatible
build-host provider is explicit.

When DTrace is enabled, set `DTRACE` to one absolute executable path. The
Perl recipe passes it to Configure as `-Dusedtrace=${DTRACE}`. Upstream runs
this path unquoted, so paths with whitespace are unsupported. The recipe
rejects an unset, empty, relative or whitespace-containing path. It does not
search `PATH` or substitute a system tool. When DTrace is disabled, the recipe
passes `-Uusedtrace` explicitly.

On Darwin and supported Solaris hosts, the recipe suggests DTrace only when
the provider is selected. An explicitly enabled option still requires a valid
provider. Cross builds use the same explicit-input rule. A target OS does not
select a host executable.

`tests/perl-dtrace.py` queries the real pkgsrc option policy with bmake. It
checks selected, missing, relative, whitespace-containing and disabled paths.
It does not execute DTrace or qualify a provider.
