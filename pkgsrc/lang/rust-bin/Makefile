# $NetBSD: Makefile,v 1.84 2026/07/03 20:58:49 he Exp $

DISTNAME=	rust-1.100.1
PKGNAME=	${DISTNAME:S/rust/rust-bin/1}
CATEGORIES=	lang
MASTER_SITES=	https://static.rust-lang.org/dist/
# Keep the cache path stable while official host archives and legacy NetBSD
# bootstrap archives use different release versions.
DIST_SUBDIR=	rust-bin

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://rust-lang.org/
COMMENT=	Safe, concurrent, practical language (pre-built distribution)
LICENSE=	mit OR apache-2.0

CONFLICTS+=	rust-[0-9]*

# Rust upstream provided binaries
ONLY_FOR_PLATFORM+=	Darwin-*-aarch64
ONLY_FOR_PLATFORM+=	Darwin-*-x86_64
ONLY_FOR_PLATFORM+=	FreeBSD-*-x86_64
ONLY_FOR_PLATFORM+=	Linux-*-aarch64
ONLY_FOR_PLATFORM+=	Linux-*-i386
ONLY_FOR_PLATFORM+=	Linux-*-x86_64
ONLY_FOR_PLATFORM+=	NetBSD-*-x86_64

# he@NetBSD.org provided binaries
ONLY_FOR_PLATFORM+=	NetBSD-*-aarch64
ONLY_FOR_PLATFORM+=	NetBSD-*-aarch64eb
ONLY_FOR_PLATFORM+=	NetBSD-*-earmv7hf
ONLY_FOR_PLATFORM+=	NetBSD-*-earmv6hf
ONLY_FOR_PLATFORM+=	NetBSD-*-powerpc
ONLY_FOR_PLATFORM+=	NetBSD-*-sparc64
ONLY_FOR_PLATFORM+=	NetBSD-*-riscv64

NETBSD_REPO=	https://cdn.NetBSD.org/pub/pkgsrc/distfiles/LOCAL_PORTS/rust/

CHECK_RELRO_SKIP+=	lib/rustlib/*/bin/*

CHECK_SHLIBS_SKIP+=	bin/cargo-clippy
CHECK_SHLIBS_SKIP+=	bin/rustfmt

# Bootstraps built for 9.0 or newer, -8 gcc is too old...
BROKEN_ON_PLATFORM+=	NetBSD-8.*

# Binary distributions aren't built as PIE.
MKPIE_SUPPORTED=	no

NO_BUILD=	yes
USE_TOOLS+=	bash pax
WRKSRC=		${WRKDIR}/${DISTFILES:C/.tar.[gx]z//}

GENERATE_PLIST+=	find ${DESTDIR}${PREFIX} \( -type f -o -type l \) -print | \
			sed 's,${DESTDIR}${PREFIX}/,,' | ${SORT} ;

INSTALLATION_DIRS=	bin ${PKGMANDIR} share/doc/cargo/bash_completion.d

.include "../../mk/bsd.prefs.mk"
.include "options.mk"

# The native package records libz.so.1 under LOCALBASE. The base copy
# cannot satisfy that path on a clean installation.
.if ${MACHINE_PLATFORM:MNetBSD-*-x86_64} && ${USE_CROSS_COMPILE:Uno:tl} != "yes"
PKGREVISION=	1
DEPENDS+=	zlib-[0-9]*:../../devel/zlib
.endif

# Do not extract the large documentation components when the doc option is
# disabled. Keep the normal complete extraction when the option is enabled.
.if empty(PKG_OPTIONS:Mdoc)
EXTRACT_OPTS+=	-x
EXTRACT_ELEMENTS+=	*/rust-docs */rust-docs/*
EXTRACT_ELEMENTS+=	*/rust-docs-json-preview */rust-docs-json-preview/*
.endif

# EmberBSD does not update the NetBSD bootstrap archives without a checked 1.100.1 replacement here.
# Keep their package identity and archive version at the last verified release.
.if ${OPSYS} == "NetBSD" && (${MACHINE_ARCH} == "aarch64" || \
	${MACHINE_ARCH} == "aarch64eb" || ${MACHINE_ARCH} == "earmv6hf" || \
	${MACHINE_ARCH} == "earmv7hf" || ${MACHINE_ARCH} == "powerpc" || \
	${MACHINE_ARCH} == "sparc64" || ${MACHINE_ARCH} == "riscv64")
PKGNAME=	rust-bin-1.100.0
.endif

# This is the build-host compiler. Cross builds use it as a tool dependency
# with a target std package; the target gets no prebuilt Rust compiler.
# A skip, not a failure: a cross bulk lists it as outside the profile, and
# refuses any target package that depends on it.
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PKG_SKIP_REASON+=	"rust-bin is a build-host compiler; it is not built for the target"
.endif

.if ${OPSYS} == "NetBSD" && ${OPSYS_VERSION} < 080000
BROKEN+=		"Bootstrap unavailable for old NetBSD version"
.endif

DISTFILES:=	# empty

# Rust upstream provided binaries

.if ${MACHINE_PLATFORM:MDarwin-*-aarch64} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	aarch64-apple-darwin
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if ${MACHINE_PLATFORM:MDarwin-*-x86_64} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	x86_64-apple-darwin
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if ${MACHINE_PLATFORM:MFreeBSD-*-x86_64} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	x86_64-unknown-freebsd
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if ${MACHINE_PLATFORM:MLinux-*-i386} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	i686-unknown-linux-gnu
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if (${MACHINE_PLATFORM:MLinux-*-aarch64} && !empty(GLIBC_VERSION)) || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	aarch64-unknown-linux-gnu
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if (${MACHINE_PLATFORM:MLinux-*-aarch64} && empty(GLIBC_VERSION)) || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	aarch64-unknown-linux-musl
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if (${MACHINE_PLATFORM:MLinux-*-x86_64} && !empty(GLIBC_VERSION)) || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	x86_64-unknown-linux-gnu
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if (${MACHINE_PLATFORM:MLinux-*-x86_64} && empty(GLIBC_VERSION)) || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	x86_64-unknown-linux-musl
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif
.if ${MACHINE_PLATFORM:MNetBSD-*-x86_64} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	x86_64-unknown-netbsd
DISTFILES:=	${DISTFILES} ${DISTNAME}-${RUST_ARCH}.tar.gz
.endif

# NetBSD provided binaries:

NBSUF=

.if ${MACHINE_PLATFORM:MNetBSD-*-aarch64} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	aarch64-unknown-netbsd
DN:=		rust-1.100.0${NBSUF}
EXTRACT_SUFX=	.tar.xz
DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
DISTFILES:=	${DISTFILES} ${DF}
SITES.${DF}=	${NETBSD_REPO}
.endif
.if ${MACHINE_PLATFORM:MNetBSD-*-aarch64eb} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	aarch64_be-unknown-netbsd
DN:=		rust-1.100.0${NBSUF}
EXTRACT_SUFX=	.tar.xz
DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
DISTFILES:=	${DISTFILES} ${DF}
SITES.${DF}=	${NETBSD_REPO}
.endif
.if ${MACHINE_PLATFORM:MNetBSD-*-earmv6hf} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	armv6-unknown-netbsd-eabihf
DN:=		rust-1.100.0${NBSUF}
EXTRACT_SUFX=	.tar.xz
DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
DISTFILES:=	${DISTFILES} ${DF}
SITES.${DF}=	${NETBSD_REPO}
.endif
.if ${MACHINE_PLATFORM:MNetBSD-*-earmv7hf} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	armv7-unknown-netbsd-eabihf
DN:=		rust-1.100.0${NBSUF}
EXTRACT_SUFX=	.tar.xz
DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
DISTFILES:=	${DISTFILES} ${DF}
SITES.${DF}=	${NETBSD_REPO}
.endif
#.if ${MACHINE_PLATFORM:MNetBSD-*-i386}
#RUST_ARCH:=	i586-unknown-netbsd
#DN:=		rust-1.100.0${NBSUF}
#EXTRACT_SUFX=	.tar.xz
#DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
#DISTFILES:=	${DISTFILES} ${DF}
#SITES.${DF}=	${NETBSD_REPO}
#.endif
.if ${MACHINE_PLATFORM:MNetBSD-*-powerpc} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	powerpc-unknown-netbsd
DN:=		rust-1.100.0${NBSUF}
EXTRACT_SUFX=	.tar.xz
DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
DISTFILES:=	${DISTFILES} ${DF}
SITES.${DF}=	${NETBSD_REPO}
.endif
.if ${MACHINE_PLATFORM:MNetBSD-*-sparc64} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	sparc64-unknown-netbsd
DN:=		rust-1.100.0${NBSUF}
EXTRACT_SUFX=	.tar.xz
DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
DISTFILES:=	${DISTFILES} ${DF}
SITES.${DF}=	${NETBSD_REPO}
.endif
#.if ${MACHINE_PLATFORM:MNetBSD-*-mipsel}
#RUST_ARCH:=	mipsel-unknown-netbsd
#DN:=		rust-1.100.0${NBSUF}
#EXTRACT_SUFX=	.tar.xz
#DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
#DISTFILES:=	${DISTFILES} ${DF}
#SITES.${DF}=	${NETBSD_REPO}
#.endif
.if ${MACHINE_PLATFORM:MNetBSD-*-riscv64} || make(distinfo) || make(makesum) || make(mdi)
RUST_ARCH:=	riscv64gc-unknown-netbsd
DN:=		rust-1.100.0${NBSUF}
EXTRACT_SUFX=	.tar.xz
DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
DISTFILES:=	${DISTFILES} ${DF}
SITES.${DF}=	${NETBSD_REPO}
.endif

# Illumos:
#.if ${MACHINE_PLATFORM:MSunOS-*-x86_64}
#RUST_ARCH:=	x86_64-unknown-illumos
#DN:=		${DISTNAME}
#EXTRACT_SUFX=	.tar.gz
#DF:=		${DN}-${RUST_ARCH}${EXTRACT_SUFX}
#DISTFILES:=	${DISTFILES} ${DF}
#SITES.${DF}=	https://us-central.manta.mnx.io/pkgsrc/public/pkg-bootstraps/
#.endif


# Binary still extracts to plain non-nb'ed directory
WRKSRC:=	${WRKSRC:C/nb[0-9]*//}
WRKSRC:=	${WRKSRC:C/-$//}

# The installer refuses a DESTDIR whose rustlib lists components without
# manifests, which a previous interrupted install leaves (manifests are
# removed below). Start every install from an empty rustlib.
do-install:
	${RM} -rf ${DESTDIR}${PREFIX}/lib/rustlib
	cd ${.CURDIR}/files; pax -rw install.sh ${WRKSRC}
	cd ${WRKSRC} && env PKGMANDIR=${PKGMANDIR} bash ./install.sh \
	--destdir=${DESTDIR} --prefix=${PREFIX} ${RUST_INSTALLER_ARGS}
	${RM} -f ${DESTDIR}${PREFIX}/lib/rustlib/${RUST_ARCH}/bin/rust-llvm-dwp
	${RM} -f ${DESTDIR}${PREFIX}/lib/rustlib/install.log
	${RM} -f ${DESTDIR}${PREFIX}/lib/rustlib/manifest-*
	${RM} -f ${DESTDIR}${PREFIX}/lib/rustlib/uninstall.sh

# Keep loader-relative paths. Give the bundled LLVM a private identity.
# The native regression checks every actual LLVM import and selected providers.
.if ${OPSYS} == "Darwin"
MACHO_USE_LOAD_COMMANDS=	yes
CHECK_SHLIBS_SKIP=	# check every native Mach-O provider
PYTHON_FOR_BUILD_ONLY= tool
.include "../../lang/python/tool.mk"

# Inspection uses the common Mach-O selections. The SDK/caller owns the
# mutator and macOS verification service; no PATH or system-tool fallback.
RUST_DARWIN_INSTALL_NAME_TOOL?= ${EMBERBSD_DARWIN_INSTALL_NAME_TOOL:U}
RUST_DARWIN_CODESIGN?= ${EMBERBSD_DARWIN_TOOL.codesign:U}

post-install:
	${TOOL_PYTHONBIN} -B -I -S ${FILESDIR:Q}/darwin-sanitizers.py ${DESTDIR:Q}${PREFIX:Q} \
	    ${RUST_ARCH:Q} ${MACHO_LIPO:Q}
	${TOOL_PYTHONBIN} -B -I -S ${FILESDIR:Q}/darwin-llvm.py ${DESTDIR:Q}${PREFIX:Q} \
	    ${WRKDIR:Q}/darwin-llvm.json --lipo ${MACHO_LIPO:Q} --otool ${MACHO_OTOOL:Q} \
	    --install-name-tool ${RUST_DARWIN_INSTALL_NAME_TOOL:Q} \
	    --codesign ${RUST_DARWIN_CODESIGN:Q}
.else


TOOL_DEPENDS+=		patchelf-[0-9]*:../../devel/patchelf
# patchelf runs on the build host: take it from TOOLBASE, not the target PREFIX.
PATCHELF=		${TOOLBASE}/bin/patchelf

RUST_LLVM_RPATH=	${PREFIX}/lib
FORCE_RPATH=		--force-rpath

# 32-bit NetBSD ports need libatomic
.  if ${MACHINE_PLATFORM:MNetBSD-*-powerpc} || \
      ${MACHINE_PLATFORM:MNetBSD-*-earmv[67]hf} || \
      ${MACHINE_PLATFORM:MNetBSD-*-mipsel} || \
      ${MACHINE_PLATFORM:MNetBSD-*-i386}
.    include "../../devel/libatomic/buildlink3.mk"
.  endif

# The upstream LLVM tools need the GNU C++ runtime of a NetBSD base system. The
# EmberBSD base has libc++ and no GCC_3.4 in libgcc_s, so take both
# libraries from a package.
.  if (${MACHINE_PLATFORM:MNetBSD-*-x86_64} || ${MACHINE_PLATFORM:MNetBSD-*-aarch64}) && \
      !exists(${_CROSS_DESTDIR}/usr/lib/libstdc++.so.9)
DEPENDS+=	gcc16-libstdcxx9>=16.2.0:../../lang/gcc16-libstdcxx9
RUST_LIBSTDCXX_TOOLS=	llc llubi llvm-ar llvm-as llvm-cov llvm-dis llvm-link llvm-nm \
			llvm-objcopy llvm-objdump llvm-profdata llvm-readobj llvm-size \
			llvm-strip opt rust-lld
.  endif

.PHONY: fix-relative-rpath
post-install: fix-relative-rpath
fix-relative-rpath:
.  for bin in ${RUST_LIBSTDCXX_TOOLS}
	if [ -f ${DESTDIR}${PREFIX}/lib/rustlib/${RUST_ARCH}/bin/${bin} ]; then \
		${PATCHELF} ${FORCE_RPATH} --set-rpath \
		    ${PREFIX}/lib/gcc16-libstdcxx9 \
		    ${DESTDIR}${PREFIX}/lib/rustlib/${RUST_ARCH}/bin/${bin} ; \
	fi
.  endfor
.  for bin in \
	bin/cargo \
	bin/cargo-clippy \
	bin/cargo-fmt \
	bin/clippy-driver \
	bin/miri  \
	bin/rls \
	bin/rust-analyzer \
	bin/rust-demangler \
	bin/rustc \
	bin/rustdoc \
	bin/rustfmt \
	libexec/rust-analyzer-proc-macro-srv
	if [ -f ${DESTDIR}${PREFIX}/${bin} ]; then \
		${PATCHELF} ${FORCE_RPATH} --set-rpath \
		    ${PREFIX}/lib ${DESTDIR}${PREFIX}/${bin} ; \
	fi
.  endfor
# Only Linux builds link these binaries against an LLVM library
.  if ${OPSYS} == "Linux"
.    for bin in llc llvm-ar llvm-as llvm-cov llvm-dis llvm-link llvm-nm llvm-objcopy \
	   llvm-objdump llvm-profdata llvm-readobj llvm-size llvm-strip opt \
	   rust-lld gcc-ld/ld64.lld gcc-ld/ld.lld gcc-ld/lld-link gcc-ld/wasm-ld \
	   self-contained/llvm-bitcode-linker wasm-component-ld
	 ${PATCHELF} ${FORCE_RPATH} --set-rpath ${RUST_LLVM_RPATH} \
	   ${DESTDIR}${PREFIX}/lib/rustlib/${RUST_ARCH}/bin/${bin}
.    endfor
.  endif
.  for lib in lib lib/rustlib/${RUST_ARCH}/lib \
		lib/rustlib/${RUST_ARCH}/codegen-backends
	for f in ${DESTDIR}${PREFIX}/${lib}/lib*.so; do			\
		[ ! -f $$f ] && continue;				\
		${PATCHELF} ${FORCE_RPATH} --set-rpath ${PREFIX}/lib $$f;	\
	done
.  endfor
# wrong architecture binary distributed, unused except on macOS
# https://github.com/rust-lang/rust/issues/139195
# https://github.com/rust-lang/rust/issues/138943
	${RM} -f ${DESTDIR}${PREFIX}/lib/rustlib/${RUST_ARCH}/bin/rust-objcopy
.endif

.include "../../mk/bsd.pkg.mk"
