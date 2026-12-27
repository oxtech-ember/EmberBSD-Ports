# NVK: the Vulkan driver of nouveau.  Zink draws OpenGL on it.
# Origin: EmberBSD (AI-assisted).
#
# NAK, NIL and parts of NVK are Rust.  Meson takes the crates that
# subprojects/*.wrap select from subprojects/packagecache, without a download.
# Build proc macros for the host. Generate bindings and libraries for the
# target. Cross builds use the SDK Rust compiler with the target std package.
PLIST.nvk=	yes

# Build the package on the supported EmberBSD 11.2 base.  Headers from a
# newer base can expose APIs that are unavailable on 11.2.
#
.if ${USE_CROSS_COMPILE:Uno:tl} != "yes"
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
.else
EMBERBSD_NATIVE_RUST_VERSION=	1.100.1
EMBERBSD_NATIVE_RUST_COMMIT=	20ddd01716a87c0fcf06ae4752d85a4abc15bcdf
EMBERBSD_NATIVE_RUST_TARGET=	x86_64-unknown-netbsd
.include "../../lang/rust/emberbsd-native-provider.mk"
TOOL_DEPENDS+=	rust-bin-${EMBERBSD_NATIVE_RUST_VERSION}{,nb[0-9]*}:../../lang/rust-bin
.if ${EMBERBSD_CROSS_RUST_HOST_STD:Uno} != "yes"
TOOL_DEPENDS+=	rust-std-x86_64-netbsd-${EMBERBSD_NATIVE_RUST_VERSION}{,nb[0-9]*}:../../lang/rust-std-x86_64-netbsd
.endif

NVK_CROSS_FILE=	${WRKDIR}/.meson-nvk-cross
MESON_CROSS_ARGS+=	--cross-file ${NVK_CROSS_FILE:Q}
MAKE_ENV+=	LIBCLANG_PATH=${TOOLBASE}/lib CLANG_PATH=${TOOLBASE}/bin/clang
MAKE_ENV+=	RUSTFMT=${TOOLBASE}/bin/rustfmt
.endif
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
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
	${PRINTF} '%s\n' '[binaries]' \
	    "rust = ['${TOOLBASE}/bin/rustc', '--target=${EMBERBSD_NATIVE_RUST_TARGET}']" \
	    "rust_ld = '${WRAPPER_BINDIR}/cc'" \
	    "bindgen = '${TOOLBASE}/bin/bindgen'" \
	    '[properties]' \
	    "bindgen_clang_args = ['--target=${EMBERBSD_NATIVE_RUST_TARGET}', '--sysroot=${CROSS_DESTDIR}']" \
	    >${NVK_CROSS_FILE:Q}
.endif
