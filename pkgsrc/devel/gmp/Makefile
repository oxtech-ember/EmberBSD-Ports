# $NetBSD: Makefile,v 1.93 2025/05/22 09:45:47 nia Exp $

DISTNAME=	gmp-6.3.0
CATEGORIES=	devel math
MASTER_SITES=	https://gmplib.org/download/gmp/
MASTER_SITES+=	${MASTER_SITE_GNU:=gmp/}
# Use .tar.bz2 distfile so that no extra dependency on archivers/xz
# is needed when building lang/gcc* with option gcc-inplace-math.
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://gmplib.org/
COMMENT=	Library for arbitrary precision arithmetic
LICENSE=	gnu-lgpl-v3 OR gnu-gpl-v2

USE_LANGUAGES=		c c++ c99
USE_LIBTOOL=		yes
USE_TOOLS+=		autoconf gm4 makeinfo
GNU_CONFIGURE=		yes
CONFIGURE_ARGS+=	--without-readline
INFO_FILES=		yes
TEST_TARGET=		check
PKGCONFIG_OVERRIDE+=	gmp.pc.in
PKGCONFIG_OVERRIDE+=	gmpxx.pc.in

PLIST_VARS+=		cxx

.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes" && \
    ${EMBERBSD_NATIVE_CXX_ABI_NAMESPACE:U} == "__ember1"
PKGREVISION= 1
DEPENDS+= libcxx>=23.1.4nb1:../../lang/libcxx
BUILD_DEFS+= EMBERBSD_NATIVE_CXX_ABI_NAMESPACE
.endif

.if ${USE_CROSS_COMPILE:U:tl} == yes
CONFIGURE_ENV+=		CC_FOR_BUILD=${NATIVE_CC:Q}
.endif

.if empty(PKGSRC_COMPILER:Msunpro)
CONFIGURE_ARGS+=	--enable-cxx
PLIST.cxx=		yes
.endif

.if ${MACHINE_PLATFORM:MIRIX-5.*} && !empty(ABI)
ABI=			o32
.endif

.if ${MACHINE_ARCH:Mmipsn64*}
CONFIGURE_ENV+=		ABI=64
.endif

.if ${MACHINE_ARCH} == "i386" || ${MACHINE_ARCH} == "x86_64"
.  if !empty(PKGSRC_COMPILER:Msunpro)
# don't use x86 assembly (it doesn't build)
CONFIGURE_ENV+=		MPN_PATH="generic"
.  else
PKG_OPTIONS_VAR=	PKG_OPTIONS.gmp
PKG_SUPPORTED_OPTIONS=	gmp-fat mmx simd
PKG_SUGGESTED_OPTIONS=	gmp-fat
.    include "../../mk/bsd.options.mk"
###
### Support for a "fat" binary on i386, with CPU autodetection.
###
### XXX	Currently, the 'mmx' and 'simd' options imply the same thing,
###	as cpu detection is done at runtime.  Is there a more elegant
###	way to handle this?
###
.    if empty(PKG_OPTIONS:Mgmp-fat) &&	\
        (!empty(PKG_OPTIONS:Mmmx) || !empty(PKG_OPTIONS:Msimd))
PKG_OPTIONS+=	gmp-fat
.    endif
.    if !empty(PKG_OPTIONS:Mgmp-fat)
CONFIGURE_ARGS+=	--enable-fat
.    endif
.  endif
.endif

pre-configure:
	cd ${WRKSRC} && autoconf

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && \
    (${MACHINE_ARCH} == "aarch64" || ${MACHINE_ARCH} == "x86_64")
PKGREVISION=	1	# Record the base libc SONAME.
.endif

# The earlier native amd64 package was built on EmberBSD trunk and does not
# run on EmberBSD 11.1. This revision marks the build on the 11.1 base.
.if ${USE_CROSS_COMPILE:Uno:tl} != "yes" && ${OPSYS} == "NetBSD" && \
    ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	1 # base: EmberBSD 11.1
.endif
.include "../../mk/bsd.pkg.mk"
