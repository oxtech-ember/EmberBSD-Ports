# Common byacc source

Prepare the effective `devel/byacc` source from the Ports export, including
all recipe patches, using the selected SDK source-preparation API. This source
is suitable for OS integration only after its native behavior and OS-specific
patches have been reconciled; preparation alone does not establish that.

```sh
"$HOST_PREFIX/bin/python3.15" -B scripts/source-inputs/byacc/source.py \
  --sdk-source "$SDK_SOURCE" --git "$GIT" prepare \
  --archive "$DISTFILES/byacc-20260126.tgz" --patch "$HOST_PREFIX/bin/gpatch" \
  --output "$WORK/byacc-source"
"$HOST_PREFIX/bin/python3.15" -B scripts/source-inputs/byacc/source.py \
  --sdk-source "$SDK_SOURCE" --git "$GIT" verify-source --source "$WORK/byacc-source" \
  --patch "$HOST_PREFIX/bin/gpatch"
```

Prepared receipts use one effective Git recipe identity.
The output must not exist. The verifier checks recipe identity, all patches,
and the prepared tree. This operation does not install or build a package.
When source inputs or the owner have changed, also supply the current
`--archive`; the verifier prepares the current expected payload and compares
it with the unchanged record.

A scoped record names the effective recipe by Git object ids (API 3, see
`git_package_identity` in `scripts/pkgsrc-source-identity.py`): the blobs of
the recipe inputs in the pinned pkgsrc tree or the Ports overlay that replaces
them, the recipe patches and files added to them, and every infrastructure
patch that names a path in them.
`prepare` takes `--pkgsrc-export STAGE`, the stage that
`scripts/pkgsrc-export-stage.py prepare ROOT --sdk-source ... --git ... --patch ...`
published. `verify-source` of an unchanged record needs no stage; for changed
inputs the verifier compares the current prepared payload and takes the same
`--pkgsrc-export STAGE`.
Retired receipt formats must be prepared again.
Each owner refuses the stage unless the Ports commit, the pinned pkgsrc
commit, the overlay inputs and the patch tool still match its receipt.
When the owner or the effective recipe changed since preparation, verification
prepares the expected payload from that same stage.
