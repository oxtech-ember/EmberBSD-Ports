# LiteRT-LM CPU package

`local-ai/litert-lm` installs LiteRT-LM 0.21.0's CPU Engine command line for EmberBSD/NetBSD 11.2 AArch64. The executable is `/usr/pkg/bin/ember-litert-lm`. It loads a caller-supplied `.litertlm` or `.task` model and runs local inference. Model files are not installed by the package.

The package build requires `local-ai/litert-runtime` 2.5.0nb1. LiteRT runtime supplies the shared C API and the CPU implementation archives under `/usr/pkg/lib/litert/`; the LiteRT-LM build links its CPU Engine against those archives. This build disables GPU, NPU, and XNNPACK. It includes the SentencePiece tokenizer. It does not provide a service or download model data.

## Use the CLI

Run one inference with a model that includes a compatible tokenizer:

```sh
/usr/pkg/bin/ember-litert-lm infer /path/to/model.litertlm \
  'Your model-specific prompt' 64 2
```

The final arguments set the output token limit and CPU worker count. `verify` runs two independent greedy sessions and requires identical text and token IDs:

```sh
/usr/pkg/bin/ember-litert-lm verify /path/to/model.litertlm \
  'Hello world!' 8 2
```

`reject` succeeds when a missing or malformed model is refused:

```sh
/usr/pkg/bin/ember-litert-lm reject /path/to/malformed.litertlm
```

Disk-backed packed weights are off by default. To enable the cache, set `EMBER_LITERT_CACHE_DIR` to an existing writable directory. The caller owns its contents and cleanup. Large models can otherwise exceed available RAM.

## Verify the packaged CPU path

Run the same check with the source archive for LiteRT-LM 0.21.0.
The test checks the fixture digest, rejects a missing and a malformed model,
and compares the output of two independent CPU sessions.

```sh
sh probes/litert-lm/test.sh /usr/pkg/bin/ember-litert-lm /path/to/LiteRT-LM-0.21.0
```

The fixture tests the engine. It does not measure language quality.

## Source profile

The source probe in this directory still targets LiteRT-LM 0.18.0.
It uses [the same CLI source](../../pkgsrc/local-ai/litert-lm/files/engine-cli.cc)
and the same test fixture. Its board results apply only to that source build.
See [the CPU profile](../litert/) and [provenance](PROVENANCE.md).
