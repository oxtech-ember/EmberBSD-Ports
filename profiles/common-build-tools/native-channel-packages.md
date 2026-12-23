# Native build on top of channel packages

The package channel splits LLVM and Wayland into a runtime package and a
`-devel` package. A native build uses the full packages by default. Set
`EMBERBSD_SPLIT_SDK=yes` when the build prefix has channel packages.

Use this procedure for a package that has no cross recipe. NVK in
`graphics/MesaLib` is one example.

## Build root

Build native packages on EmberBSD 11.2. Use the 11.2 headers and libraries
to keep the imported symbols consistent with the installed system.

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
# Label the packages with the supported base.  uname shows the kernel
# of the build host.
NATIVE_OS_VERSION=	11.2
OS_VERSION=		11.2
```

Set `CURL_CA_BUNDLE` to the CA file of `mozilla-rootcerts`. Do not set
`PKG_PATH`: pkgsrc refuses it.

## Base libelf

Use the `devel/elftoolchain` recipe from the shared Ports tree.
`graphics/MesaLib` checks it against the base library and
`/usr/share/emberbsd/ports/elftoolchain.distinfo`. If the inputs differ,
set `EMBERBSD_MESA_BASE_LIBELF_RECIPE` in `MAKECONF` to the recipe directory
from the Ports revision that built the installed 11.2 base.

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

Before publication, check that each import of the new package is in EmberBSD 11.2 or in a dependency.
