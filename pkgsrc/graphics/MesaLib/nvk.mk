# NVK: the Vulkan driver of nouveau.  Zink draws OpenGL on it.
# Origin: EmberBSD (AI-assisted).
#
# NAK, NIL and parts of NVK are Rust.  Meson takes the crates that
# subprojects/*.wrap select from subprojects/packagecache, without a download.
# A cross build needs a Rust cross file and the target headers for bindgen;
# nobody has checked that yet, so only a native build includes this file.

# The package revision is in the final native amd64 block of the Makefile:
# profiles/common-build-tools/patches/native-base-floor-libraries.patch.
PLIST.nvk=	yes

# Build the package on the oldest supported base.  The pthread.h of a newer
# base renames pthread_condattr_*, and then no GL library loads on EmberBSD 11.1.
#
# The channel builds the native amd64 package like its cross-built ones: with
# pkgsrc expat and the C++ runtime of the pkgsrc LLVM packages.
USE_BUILTIN.expat=	no
LDFLAGS+=	-L${PREFIX}/llvm/lib ${COMPILER_RPATH_FLAG}${PREFIX}/llvm/lib
BUILDLINK_PASSTHRU_DIRS+=	${PREFIX}/llvm/lib
BUILDLINK_PASSTHRU_RPATHDIRS+=	${PREFIX}/llvm/lib
DEPENDS+=	libcxx>=23.1.8:../../lang/libcxx
DEPENDS+=	libcxxabi>=23.1.8:../../lang/libcxxabi
DEPENDS+=	libunwind>=23.1.8:../../lang/libunwind

TOOL_DEPENDS+=	rust-bin>=1.100.1:../../lang/rust-bin
TOOL_DEPENDS+=	rust-bindgen>=0.73.2:../../devel/rust-bindgen
# devel/cbindgen takes lang/rust/cargo.mk.  Set RUST_TYPE=bin in MAKECONF, or
# it builds Rust from source.
TOOL_DEPENDS+=	cbindgen>=0.29.4:../../devel/cbindgen

NVK_CRATES=	proc-macro2/1.0.86 quote/1.0.35 syn/2.0.87 \
		unicode-ident/1.0.12 paste/1.0.14 rustc-hash/2.1.1
DISTFILES=	${DEFAULT_DISTFILES}
EXTRACT_ONLY=	${DEFAULT_DISTFILES}
.for c in ${NVK_CRATES}
DISTFILES+=	${c:S,/,-,}.tar.gz
SITES.${c:S,/,-,}.tar.gz=	-https://static.crates.io/crates/${c}/download
.endfor

NVK_NATIVE_FILE=	${WRKDIR}/.meson-nvk-native
MESON_NATIVE_EXTRA_ARGS+=	--native-file ${NVK_NATIVE_FILE:Q}

pre-configure: nvk-pre-configure
.PHONY: nvk-pre-configure
nvk-pre-configure:
	${MKDIR} ${WRKSRC}/subprojects/packagecache
.for c in ${NVK_CRATES}
	${CP} ${DISTDIR}/${DIST_SUBDIR}/${c:S,/,-,}.tar.gz ${WRKSRC}/subprojects/packagecache/
.endfor
	${PRINTF} '%s\n' '[binaries]' "rust = '${TOOLBASE}/bin/rustc'" \
	    "bindgen = '${TOOLBASE}/bin/bindgen'" \
	    "cbindgen = '${TOOLBASE}/bin/cbindgen'" >${NVK_NATIVE_FILE}
