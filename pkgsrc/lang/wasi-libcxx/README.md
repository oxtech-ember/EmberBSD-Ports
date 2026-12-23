# WASI libc++

This recipe builds libc++, libc++abi, and the exception-mode libunwind from
the LLVM 23.1.8 source archive recorded in `distinfo`. It uses LLVM's
`runtimes` CMake project and the selected EmberBSD SDK tools.

The `noeh` build contains libc++ and libc++abi with exceptions and the LLVM
unwinder disabled. The `eh` build enables WebAssembly exceptions and embeds
libunwind objects in static libc++abi. Both variants install libraries under
Clang's `wasm32-wasip1/{noeh,eh}` search directories. Each mode installs only
its generated `__config_site` in the target-specific include directory. The
shared public headers live in `wasi/include/c++/v1`.

The two source patches retain their WASI SDK provenance in their headers.
`patch-libunwind-wasm-export.patch` prevents unsupported `__declspec` on WASM.
`patch-wasi-sdk-libcxx-locale.patch` excludes an IBM-only locale header off
MVS. The recipe installs the LLVM libc++, libc++abi, and libunwind license
texts.

See `tests/README.md` for two Clang driver link checks. They compile without
manual C++ runtime or unwinder libraries.
