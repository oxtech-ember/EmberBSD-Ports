# libad9361-iio

This recipe pins upstream tag `v0.3`, commit `780b21a` (2023-05-25).
The upstream CMake project reports library version `0.2` and SONAME `0`;
the package preserves that ABI as `libad9361.so.0.2` and `libad9361.so.0`.

The only runtime dependency is the shared `devel/libiio` 1.0.0 provider.
Upstream libad9361 still calls the ABI 0 API. The recipe selects libiio's
official compatibility header at `include/iio-compat-0/iio.h` and its
`libiio.so.0` compatibility library. It does not build or ship an older
libiio runtime. Python, MATLAB, Doxygen, and hardware test targets stay outside
the package.

The source archive is from the upstream GitHub tag. `distinfo` contains its
verified BLAKE2s, SHA512, and size. Upstream retains copyright and LGPL-2.1
licensing. No source patch is included.
