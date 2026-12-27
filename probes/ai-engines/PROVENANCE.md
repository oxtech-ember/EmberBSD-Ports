# AI engine checks and model provenance

The MIT-licensed, AI-assisted test programs consume installed packages.
The [ONNX Runtime port](../onnxruntime/PROVENANCE.md) owns the runtime
source, license notices and platform patches. The tests have no private
copies of ONNX, its dependencies or its build rules.

The [Silero VAD 6.2.3 release](https://github.com/snakers4/silero-vad/releases/tag/v6.2.3)
is pinned in the [archive manifest](../onnxruntime/model-sources.tsv).
Its source revision is `5cd7945676eb32225748052e2e6a0580e4686a08`.
The model and recording retain the MIT license of the Silero Team.
The [asset manifest](models.tsv) pins the exact model and WAV file.
The C++ test follows the state and context protocol of the upstream ONNX wrapper.

## RNNoise upstream backport

[rnnoise-upstream-arm-build.patch](patches/rnnoise-upstream-arm-build.patch)
is the unchanged upstream commit
[372f7b4b76cde4ca1ec4605353dd17898a99de38](https://github.com/xiph/rnnoise/commit/372f7b4b76cde4ca1ec4605353dd17898a99de38),
by Timothy B. Terriberry, 2024-04-15. Patch SHA256:
`c491dfba7784ba027f7293259652053bb63bc834aae693269e4b5cf1dda54b05`.
It was committed after the 0.2 release. It replaces the missing Opus header
and macros with RNNoise equivalents and fixes related x86 includes.
The unpatched release fails compiling its NEON code. Native compiler evidence
records the missing header; the patched ARM64 library and 144,000-sample
installed consumer passed in the EMBER64 VM.
This is an accepted upstream fix backported unchanged, not a new local fix.
