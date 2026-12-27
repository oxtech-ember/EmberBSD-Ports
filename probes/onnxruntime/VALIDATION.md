# Check the installed ONNX Runtime

Use the selected SDK CMake, compilers and target sysroot. Install the
runtime and its dependencies from the same catalog. Use the provider
metadata check on a build sysroot that also has the build dependencies.

```sh
python3 probes/onnxruntime/tests/common-providers.py \
  --source "$PATCHED_ORT" --sysroot "$SYSROOT" --cmake "$CMAKE"
```

This checks installed CMake targets for the default package. It verifies
that configuration fails when Abseil, Protobuf, ONNX or Dawn is missing.
It does not compile or run target code.

## Installed C and C++ clients

Use the SDK toolchain file for a cross build. For a native build, omit
the toolchain argument and select the installed Ports prefix.

```sh
cmake -S probes/onnxruntime/tests/installed -B "$BUILD" \
  -DCMAKE_TOOLCHAIN_FILE="$TOOLCHAIN" -DCMAKE_PREFIX_PATH=/usr/pkg \
  -DCMAKE_INSTALL_PREFIX=/usr/pkg -DCMAKE_INSTALL_RPATH=/usr/pkg/lib \
  -DORT_WEBGPU_PLUGIN=/usr/pkg/lib/libonnxruntime_providers_webgpu.so
cmake --build "$BUILD"
DESTDIR="$TEST_ROOT" cmake --install "$BUILD"
```

Run these programs as an unprivileged user in a writable directory on
the target. The first program uses the installed ONNX library to create
and check a model. The clients must accept the valid input, reject
malformed input and a wrong shape, and run again.

```sh
export LD_BIND_NOW=1
/usr/pkg/bin/write-model valid.onnx bad.onnx
/usr/pkg/bin/runtime-c valid.onnx bad.onnx
/usr/pkg/bin/runtime-cxx valid.onnx bad.onnx
/usr/pkg/bin/ort-webgpu /usr/pkg/lib/libonnxruntime_providers_webgpu.so
```

For a CPU-only package, omit the plugin argument and the last command.
A native build also supports `ctest --test-dir "$BUILD" --output-on-failure`.

The plugin test resolves the module and both factory entry points.
The [Dawn client](../dawn-vulkan/installed) creates a native instance.
Verify GPU discovery and inference separately on a Vulkan device.
See the [extended target checks](README.md#target-acceptance-driver) for
the application, threading, model and package lifecycle tests.
