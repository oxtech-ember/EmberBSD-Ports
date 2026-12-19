# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Builds only the C++ runtime from the shared
# GCC 16 sources: libstdc++ under the name that the NetBSD base system gives it,
# and the libgcc_s of the same build.

# Only the C++ compiler is necessary to build the library.
PKG_OPTIONS.gcc16+=	gcc-c++ gcc-inplace-math -gcc-cobol -gcc-fortran \
			-gcc-objc -gcc-objc++ -gcc-graphite -nls

.include "../../lang/gcc16/Makefile.common"

# EmberBSD trunk has no as or ld in the base system. Use devel/binutils.
CONFIGURE_ARGS.NetBSD:=	${CONFIGURE_ARGS.NetBSD:N--with-as=*:N--with-ld=*}
CONFIGURE_ARGS+=	--with-gnu-as --with-as=${LOCALBASE}/bin/gas
CONFIGURE_ARGS+=	--with-gnu-ld --with-ld=${LOCALBASE}/bin/gld

PKGNAME=	gcc16-libstdcxx9-${GCC16_DIST_VERSION}
CATEGORIES=	lang
COMMENT=	GCC 16 C++ runtime for programs built for a NetBSD base system
LICENSE=	gnu-gpl-v3
INFO_FILES=	no

# A program built with the GCC of the NetBSD base system needs these files.
# The libraries stay in their own directory. A consumer adds it to its rpath,
# so no other program takes this libgcc_s instead of the base one.
ONLY_FOR_PLATFORM=	NetBSD-*-x86_64 NetBSD-*-aarch64

# The library of the base system must stay the only one.
.if exists(${_CROSS_DESTDIR}/usr/lib/libstdc++.so.9)
PKG_SKIP_REASON+=	"The base system has libstdc++.so.9"
.endif
.if ${USE_CROSS_COMPILE:U:tl} == "yes"
PKG_SKIP_REASON+=	"This recipe builds the library for the build host only"
.endif

TOOL_DEPENDS+=	binutils>=2.47:../../devel/binutils
USE_TOOLS+=	pax

BOOT_LDFLAGS=		-static-libstdc++ -static-libgcc ${LDFLAGS}
BUILDLINK_TRANSFORM+=	rm:-stdlib=libc++
_LIBSTDCXX_DIR=		lib/gcc16-libstdcxx9
_LIBSTDCXX_LDFLAGS=	${COMPILER_RPATH_FLAG}${PREFIX}/${_LIBSTDCXX_DIR} \
			${LDFLAGS:M${COMPILER_RPATH_FLAG}*:N*/usr/lib*} \
			${LDFLAGS:M-Wl,-z*}
CONFIGURE_ENV+=		LDFLAGS_FOR_TARGET=${_LIBSTDCXX_LDFLAGS:Q}
CONFIGURE_ENV+=		CFLAGS_FOR_TARGET=-O2 CXXFLAGS_FOR_TARGET=-O2

CONFIGURE_ARGS+=	--enable-languages=c,c++
CONFIGURE_ARGS+=	--enable-shared --disable-bootstrap
CONFIGURE_ARGS+=	--disable-multilib --disable-nls --disable-libssp
CONFIGURE_ARGS+=	--disable-libgomp --disable-libquadmath --disable-libatomic
CONFIGURE_ARGS+=	--disable-libsanitizer --disable-libvtv --disable-libcc1
CONFIGURE_ARGS+=	--disable-lto --disable-gcov

# NetBSD gives its libstdc++ the major version 9.
SUBST_CLASSES+=		libstdc
SUBST_STAGE.libstdc=	pre-configure
SUBST_MESSAGE.libstdc=	Setting the libstdc++ major version to 9
SUBST_FILES.libstdc=	libstdc++-v3/configure
SUBST_SED.libstdc=	-e 's,libtool_VERSION=6:,libtool_VERSION=9:,g'

BUILD_DIRS=		${OBJDIR}
BUILD_TARGET=		all-gcc all-target-libgcc all-target-libstdc++-v3

_LIBSTDCXX_BUILT=	${WRKSRC}/${OBJDIR}/${MACHINE_GNU_PLATFORM}/libstdc++-v3/src/.libs
_LIBGCC_BUILT=		${WRKSRC}/${OBJDIR}/${MACHINE_GNU_PLATFORM}/libgcc
_LIBSTDCXX_DOC=		share/doc/gcc16-libstdcxx9

do-install:
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/${_LIBSTDCXX_DIR} ${DESTDIR}${PREFIX}/${_LIBSTDCXX_DOC}
	cd ${_LIBSTDCXX_BUILT} && pax -rw libstdc++.so.9 libstdc++.so.9.* ${DESTDIR}${PREFIX}/${_LIBSTDCXX_DIR}/
	${INSTALL_LIB} ${_LIBGCC_BUILT}/libgcc_s.so.1 ${DESTDIR}${PREFIX}/${_LIBSTDCXX_DIR}/
	# The debug data of libgcc_s names the build directory.
	${LOCALBASE}/bin/gstrip --strip-debug ${DESTDIR}${PREFIX}/${_LIBSTDCXX_DIR}/libgcc_s.so.1
	${INSTALL_DATA} ${WRKSRC}/../${DISTNAME}/COPYING3 ${WRKSRC}/../${DISTNAME}/COPYING.RUNTIME ${DESTDIR}${PREFIX}/${_LIBSTDCXX_DOC}/

GENERATE_PLIST+=	cd ${DESTDIR}${PREFIX} && \
			${FIND} ${_LIBSTDCXX_DIR} ${_LIBSTDCXX_DOC} \( -type f -o -type l \) -print | ${SORT};

.include "../../mk/bsd.pkg.mk"
