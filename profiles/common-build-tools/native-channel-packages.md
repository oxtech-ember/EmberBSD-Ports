# Native build on top of channel packages

The package channel splits LLVM and Wayland into a runtime package and a
`-devel` package. A native build uses the full packages by default. Set
`EMBERBSD_SPLIT_SDK=yes` when the build prefix has channel packages.

Use this procedure for a package that has no cross recipe. NVK in
`graphics/MesaLib` is one example.

## Build root

Use the base system of the oldest supported release, EmberBSD 11.1. The headers
of a newer base can add symbols that the oldest release does not have. For
example, `pthread.h` can rename `pthread_condattr_*`.

Install these channel packages into `/usr/pkg`:

- `llvm`, `llvm-devel`, `clang`, `lld`, `compiler-rt`;
- `libcxx`, `libcxx-devel`, `libcxxabi-devel`, `libunwind-devel`;
- `wayland`, `wayland-devel`;
- the other dependencies that the channel has.

Select packages from the channel catalog. The signed release can list packages
that the catalog no longer has.

## Configuration

Export the Ports tree as the [export guide](../../docs/pkgsrc-export.md) tells.
Then write a `MAKECONF` file:

```make
.include "/absolute/export/pkgsrc/EMBERBSD-DEFAULTS-MK.CONF"
EMBERBSD_SPLIT_SDK=	yes
EMBERBSD_SDK_SOURCE=	/absolute/EmberBSD-SDK
PKGSRC_COMPILER=	clang
CLANGBASE=		/usr/pkg
X11_TYPE=		modular
RUST_TYPE=		bin
PKG_DBDIR=		/usr/pkg/pkgdb
FETCH_USING=		curl
DEPENDS_TARGET=		install
PKG_AR=			/usr/pkg/bin/llvm-ar
PKG_RANLIB=		/usr/pkg/bin/llvm-ranlib
PKG_NM=			/usr/pkg/bin/llvm-nm
PKG_STRIP=		/usr/pkg/bin/llvm-strip
PKG_LD=			/usr/pkg/bin/ld.lld
PKG_OBJCOPY=		/usr/pkg/bin/llvm-objcopy
PKG_OBJDUMP=		/usr/pkg/bin/llvm-objdump
PKG_READELF=		/usr/pkg/bin/llvm-readelf
TOOLS_PLATFORM.readelf=	/usr/pkg/bin/llvm-readelf
TOOLS_PATH.readelf=	/usr/pkg/bin/llvm-readelf
# Label the packages with the oldest supported base.  uname shows the kernel
# of the build host.
NATIVE_OS_VERSION=	11.1
OS_VERSION=		11.1
```

Set `CURL_CA_BUNDLE` to the CA file of `mozilla-rootcerts`. Do not set
`PKG_PATH`: pkgsrc refuses it.

## Base libelf

`graphics/MesaLib` checks the libelf of the base system. It compares the base
with the recipe that built that library. The file
`/usr/share/emberbsd/ports/elftoolchain.distinfo` identifies the recipe.

An older base has an older recipe. Get the recipe from the Ports revision of
that base and select it in `MAKECONF`. For EmberBSD 11.1:

```sh
mkdir /absolute/libelf-111 && cd /absolute/ports
git fetch origin 2d5e67532cd4cbf8a0e6a868377542525e76b494
git archive FETCH_HEAD pkgsrc/devel/elftoolchain \
    pkgsrc/lang/llvm/files/sdk_source.py | tar -xf - -C /absolute/libelf-111
```

```make
EMBERBSD_MESA_BASE_LIBELF_RECIPE= /absolute/libelf-111/pkgsrc/devel/elftoolchain
```

## Build

The channel can have an older `spirv-llvm-translator` than the recipe. Build and
install it from the same export first:

```sh
cd /absolute/export/pkgsrc/parallel/spirv-llvm-translator
make install MAKECONF=/absolute/mk.conf
cd ../../graphics/MesaLib
make package MAKECONF=/absolute/mk.conf
```

pkgsrc builds the other missing build tools from the same tree.

Before publication, check that each import of the new package is in the oldest
supported base or in a dependency.
