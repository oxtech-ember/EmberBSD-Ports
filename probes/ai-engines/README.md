# Installed AI engine checks

Use the [ONNX Runtime package](../onnxruntime/README.md). This probe builds
clients only. It uses the installed CMake targets for ONNX Runtime and any
installed ncnn and RNNoise providers. CMake reports missing optional providers.

## Native checks

Select the SDK tool prefix in `PATH` and set `CC` and `CXX` to its compilers.
Use an absolute path for a new work directory and the shared archive cache.

```sh
sh probes/ai-engines/build.sh "$WORK" "$DISTDIR"
COMMON_PREFIX=/usr/pkg sh probes/ai-engines/test.sh "$WORK"
```

The first command verifies one [Silero archive](../onnxruntime/model-sources.tsv)
and extracts the [pinned fixtures](models.tsv) with their license.
Run the second command again after updating a library.
It checks the installed inference API and the Silero model. It also checks
that invalid models and recordings fail. See [provenance](PROVENANCE.md).

The [runtime checks](../onnxruntime/VALIDATION.md) also support cross builds.
Run `runtime/onnx-affinity-contract` from the test build directory on
EmberBSD with permission to set thread affinity and two available CPUs.
The inference tests do not require this permission.

For optional source checks on native EmberBSD, set `PORTS_ORT_SOURCE` to the
patched ONNX Runtime source directory in the Ports work tree. These checks
require the build headers. The ordinary tests only need the installed packages.
