# Package revision rules

Change `PKGREVISION` only when installed package output changes for the built
role and architecture. A revision changes the package name and prevents reuse
of the previous package identity.

Raise it for a change to compiled source, package options, build flags,
configure arguments, `PLIST`, install scripts or installed files. Raise the
consumer revision when its provider's SONAME or install name changes, and
raise the provider's `BUILDLINK_ABI_DEPENDS` in the same change. When the
change affects only the native or target role, or one architecture, scope the
revision to that build.

Do not raise a revision for documentation, comments, tests, license text or
dependency patterns that existing installed providers already satisfy. Do not
align revision numbers across targets. A provider update with unchanged ABI
does not require consumer revisions. The
[cross-bulk reuse key](../../profiles/common-build-tools/cross/docs/reuse-key.md#reuse-key)
rebuilds affected consumers when their actual provider ABI changes.

Before you publish a revision change, run this check from the repository root.

```sh
python3 scripts/check-cross-revisions.py pkgsrc --base origin/main
```

The check rejects a bookkeeping-only revision increase.
It follows literal includes to find changes in shared recipe inputs such as Cargo catalogs.
A provider buildlink must raise its ABI floor to justify a consumer revision. It resolves package
versions from literal recipe includes, compares dependency floors in pkgsrc
version order and checks included `buildlink3.mk` ABI floors. It cannot infer
versions generated only during a build. Review any such package explicitly.

## Rebuild for the supported base

The supported base for new packages is EmberBSD 11.2. A package built on a newer system
can need functions that the 11.2 base does not have. Build it on 11.2 and raise
its revision so clients do not reuse the older archive. The recipe does not
change, so mark the revision line.

```make
PKGREVISION=	2 # base: EmberBSD 11.2
```

The check accepts this bump only when the marker is on the line that raises or
adds the revision. The marker has this exact form: one `#`, `base: EmberBSD`
and a release number. Scope the revision to the build and architecture that had
the defect. The marker records the base used when that revision was added. Do
not rewrite historical markers or change numeric revisions only because the
supported-release text changes. Do not use the marker for other changes.

Use `scripts/compare-built-providers.py` when provider ABI evidence is needed.
For a failed build with unchanged package inputs, use the narrowest supported
work-directory recovery instead of changing `PKGREVISION`.
