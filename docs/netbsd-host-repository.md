# NetBSD amd64 host repository

This guide gives the order to build and publish host tools for a NetBSD amd64
system as native packages. Cross builds use the `netbsd-amd64` target
repository. Host tools use a separate repository in the same signed channel.

## Repository identity

| Field | Value |
| --- | --- |
| `id` | `netbsd-amd64-host`. The `netbsd-amd64` id belongs to the target repository. The SDK refuses to change the platform of a published id. |
| `host` | `{"os": "NetBSD", "arch": "amd64", "abi": LABEL, "runtime": "libc++"}` |
| `target` | `null` |
| `exact_prefix` | The `LOCALBASE` of the native prefix, for example `/usr/pkg`. |
| `abi_roots` | Local [NetBSD reference trees](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/binary-catalog.md#check-the-netbsd-11-package-abi) for the host CPU. |
| Roots | `PKGPATH@native`. |

`LABEL` follows the
[SDK ABI rule](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/signed-release-format.md):
`netbsd-<major>`, for example `netbsd-11`. `ember-sdk` compares the label of
the client configuration with the running system.

A NetBSD ELF package keeps its prefix in RUNPATH and in generated files, so
it cannot claim prefix independence. The SDK
[`exact_prefix` rules](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/binary-catalog.md#exact-prefix-host-packages)
define the publisher checks, the signed summary field and the hook policy.

## Build

1. Select the shared Ports export, SDK and native `MAKECONF` for the NetBSD
   amd64 host. The native prefix must be the exact prefix above.
2. Export the runtime graph of the host roots. Use `--mode native`, the host
   triplet and `--dependency-phase runtime`:

   ```sh
   python3 scripts/export-build-graph.py --mode native \
     --target amd64 --triplet x86_64--netbsd --dependency-phase runtime \
     --root devel/cmake --root devel/ninja-build ... \
     --sdk-source "$SDK" --pkgsrc "$STAGE/pkgsrc" --makeconf "$HOST_MAKECONF" \
     --bmake "$BMAKE" --pkg-admin "$PKG_ADMIN" --toolchain-input "$TOOLCHAIN" \
     --base-input "$BASE" --revision "$PORTS_COMMIT" --output host-graph.json
   ```

   The graph gives each node the id `host:PKGPATH`.
3. Build the roots with `scripts/cross-bulk.sh build` (or `selected-build`),
   with the `PKGPATH@native` list. `cross-bulk.sh package` also works. Do not
   start two runs in one `STATE`.

Each native package archive goes to `PACKAGES-native/All`. A completed root has
a row in `STATE/done` (`package` mode: `STATE/packaged`) with the root, the
`PKGNAME` and the SHA256 of that archive:

```text
devel/cmake@native cmake-4.2.0 <64 hex digits>
```

A row that ends with `native` means that the package is installed but no
archive was found. The publisher refuses it. A root that the run builds or
replaces gets a checksum.

A root that is already current in the native prefix is not built again. If
its archive is in `PACKAGES-native/All`, `build` compares it with the
installed package. The file lists from `pkg_info -f` must be equal, including
the `PKGNAME` (so version and `PKGREVISION`) and the MD5 sum of each file. If
they are equal, `build` writes an `archive-current` result: a row with the
archive SHA256 in `STATE/done` and `STATE/packaged`, and a line in
`STATE/reuse`. If they differ, or the archive is missing, the root gets no row.
This check does not prove that the archive came from the current recipe or
inputs. It does not compare the build metadata, the file modes or the files
on disk (use `pkg_admin check` for those), and it does not look at a newer
installed version. In particular it does not compare `OS_VERSION` of the
archive with the host: an archive built on another trunk version can match the
files of an installed package. The publisher refuses such a package, because it
requires one `OS_VERSION` in `+BUILD_INFO` that gives the host ABI label.
A failing `pkg_info`, a link in place of the archive and an archive that is
replaced during the check give no row. Only the exact `PKGNAME` of the recipe qualifies. For
a root that needs a rebuild, change its version or `PKGREVISION`, or build it
in a native prefix that does not hold it.

## Publish

Write `package-build.json` with one repository. Use the fields above, the graph
from the build, `"sets": []`, the selected `roots` and `"packages": {}`:

```json
{
  "schema": "emberbsd.package-build.v1",
  "release_id": "netbsd-amd64-host-1",
  "created_at": 1793700000,
  "sources": {"os": "<OS commit>", "ports": "<Ports commit>", "sdk": "<SDK commit>"},
  "repositories": [{
    "id": "netbsd-amd64-host",
    "host": {"os": "NetBSD", "arch": "amd64", "abi": "netbsd-11", "runtime": "libc++"},
    "target": null,
    "exact_prefix": "/usr/pkg",
    "abi_roots": {
      "11.1": "/work/reference/amd64/11.1",
      "11.2": "/work/reference/amd64/11.2"
    },
    "graph": "/work/host-graph.json",
    "sets": [],
    "roots": ["devel/cmake@native"],
    "packages": {}
  }]
}
```

`graph.provenance.revision` must equal `sources.ports`. Then run the
[SDK publisher](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/s3-publish-additions.md)
with the state and the native archive directory. Name every private work
directory with `--forbid-prefix`. Do not name the exact prefix or a parent of it.

```sh
python3 scripts/publish-additions.py package-build.json \
  --host-prefix "$HOST_PREFIX" --ports-root "$PORTS" --workdir "$PUBLISH_WORK" \
  --state "$STATE" --packages "$PACKAGES_NATIVE/All" \
  --state-root devel/cmake@native --state-root ... \
  --forbid-prefix "$BUILD_ROOT" --forbid-prefix "$WORK_ROOT" \
  --url "$CHANNEL_URL" --trust-root "$TRUST_ROOT" --signer-directory "$SIGNER"
```

Use `--follow` instead of `--state-root` to publish while the build runs. Use
`--receipt packaged` after `cross-bulk.sh package`. The publisher accepts
only the roots of this graph. It checks the receipt checksum, the prefix,
the CPU of ELF files, producer paths and runtime dependencies before it signs.

## Check

Install the published roots into a control prefix. Use an `ember-sdk`
configuration with the exact host entry and the same prefix:

```json
"netbsd-amd64-host": {
  "prefix": "/usr/pkg", "pkgdb": "<package database of that prefix>",
  "host": {"os": "NetBSD", "arch": "amd64", "abi": "netbsd-11", "runtime": "libc++"}
}
```

Run `ember-sdk plan` and `install` for the roots, then `pkg_admin check`.
A different `prefix` fails before `pkg_add` runs. These checks show the
package files and metadata. They do not replace a run of the installed tools on
the target system.
