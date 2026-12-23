# WASI libc++ consumer check

Build and link the fixture with the native EmberBSD SDK. It exercises libc++
headers, filesystem, exceptions, libc++abi, and libunwind.

```sh
"$PREFIX/bin/clang++" --target=wasm32-wasip1 --sysroot="$PREFIX/wasi" \
    -nostdinc++ -isystem"$PREFIX/wasi/include/c++/v1" \
    -fexceptions -fwasm-exceptions consumer.cpp \
    -L"$PREFIX/wasi/lib/wasm32-wasip1" -lc++ -lc++abi -lunwind \
    -o consumer.wasm
```
