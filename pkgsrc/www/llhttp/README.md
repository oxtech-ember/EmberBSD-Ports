# Common llhttp provider

The native library and `www/llhttp-wasi` use the same generated llhttp 9.5.0
source from the [upstream release](https://github.com/nodejs/llhttp/releases/tag/release/v9.5.0).
The native SONAME is `libllhttp.so.9.5`. Rebuild Node and Electron for the
new native SONAME. Build Undici's WASM wrappers with the matching WASI reactor.

With llhttp 9.4.4, a Darwin host build of the shared library and plain and SIMD WASI reactors
succeeded with the selected SDK Clang 23.1.4. Undici 8.12.4 generated its
wrappers from these reactors, matched the upstream wrapper generator, and
passed a loopback HTTP smoke using the existing host Node 26.13.0. This is not
installed package, new Node runtime, or target acceptance.
