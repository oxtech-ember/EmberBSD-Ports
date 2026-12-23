# WASI C++ driver checks

Build each source with the selected EmberBSD SDK Clang. The driver selects the
matching `noeh` or `eh` headers and libraries from the sysroot.

```sh
"$HOST_PREFIX/bin/clang++" --target=wasm32-wasip1 \
  --sysroot="$HOST_PREFIX/wasi" -stdlib=libc++ -fno-exceptions \
  noeh.cpp -o noeh.wasm

"$HOST_PREFIX/bin/clang++" --target=wasm32-wasip1 \
  --sysroot="$HOST_PREFIX/wasi" -stdlib=libc++ -fwasm-exceptions \
  eh.cpp -o eh.wasm
```

Both commands rely on Clang's standard library link arguments. They must not
add `-lc++`, `-lc++abi`, or `-lunwind` manually. The exception-enabled
`libc++abi.a` contains the static LLVM unwinder objects.

`noeh.cpp` checks filesystem, string, and vector use without exceptions.
`eh.cpp` checks the same libraries and throws and catches a C++ exception.
Inspect each output with `llvm-readobj --file-headers` and require WASM format.
