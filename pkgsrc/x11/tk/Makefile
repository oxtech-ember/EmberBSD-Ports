# $NetBSD: Makefile,v 1.3 2026/08/12 03:21:38 ryoon Exp $
# Adapted from x11/tk90. Local changes are AI-assisted.

DISTNAME=	tk${TK_VERSION}-src
PKGNAME=	tk-${TK_VERSION}
CATEGORIES=	x11 lang
MASTER_SITES=	${MASTER_SITE_SOURCEFORGE:=tcl/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.tcl-lang.org/
COMMENT=	Graphical toolkit for Tcl
LICENSE=	2-clause-bsd

.include "Makefile.version"

WRKSRC=			${WRKDIR}/tk${TK_VERSION}
USE_GCC_RUNTIME=	yes
GNU_CONFIGURE=		yes
GNU_CONFIGURE_ICONV=	no
CONFIGURE_DIRS=		unix
BUILD_DIRS=		${CONFIGURE_DIRS}
CONFIGURE_ARGS+=	--with-tcl=${_CROSS_DESTDIR:U}${BUILDLINK_PREFIX.tcl}/lib
CONFIGURE_ARGS+=	--enable-zipfs
CONFIGURE_ENV+=		LIB_RUNTIME_DIR=${PREFIX}/lib
PKGCONFIG_OVERRIDE+=	unix/tk.pc.in
USE_TOOLS+=		gmake ln pkg-config
TOOL_DEPENDS+=		zip-[0-9]*:../../archivers/zip
TEST_TARGET=		test
CHECK_PORTABILITY_SKIP=	win/configure

.include "options.mk"
.include "../../mk/compiler.mk"
.if ${OPSYS} == "NetBSD" && !empty(PKGSRC_COMPILER:Mclang)
.include "../../lang/tcl/export-dynamic.mk"
.endif

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# The embedded script archive and host helper must use native tools.
TOOL_DEPENDS+=		tcl>=${TCL_VERSION}:../../lang/tcl
.  if ${OPSYS} == "NetBSD"
# Autoconf can select -std=gnu23. The shared NetBSD 11 ABI predates
# the C23 strtoll entry point in the 11.2 headers.
CONFIGURE_ENV+=		ac_cv_prog_cc_c23=no
.  endif
CONFIGURE_ENV+=		CC_FOR_BUILD=${NATIVE_CC:Q}
CONFIGURE_ENV+=		ac_cv_path_tclsh=${TOOLBASE}/bin/tclsh
CONFIGURE_ENV+=		EMBERBSD_TCL_SYSTEM_NAME=${OPSYS:Q}
CONFIGURE_ENV+=		EMBERBSD_TCL_SYSTEM_RELEASE=${OS_VERSION:Q}
.endif

SUBST_CLASSES+=		tk-config
SUBST_STAGE.tk-config=	post-build
SUBST_FILES.tk-config=	unix/tkConfig.sh
# Installed consumers use target-prefix paths; the cross sysroot stays build-only.
SUBST_FILTER_CMD.tk-config= \
	TK_CONFIG_SOURCE_DIR=${WRKSRC:Q} \
	TK_CONFIG_PREFIX=${PREFIX:Q} \
	TK_CONFIG_CROSS_DESTDIR=${CROSS_DESTDIR:U:Q} \
	LC_ALL=C ${AWK:Q} -f ${FILESDIR:Q}/tkConfig.awk

PLIST_SUBST+=		SONUM=${TK_SONUM}
PLIST_SUBST+=		BASEVER=${TK_BASEVER}
PLIST_SUBST+=		VERSION=${TK_VERSION}

post-install:
	cd ${WRKSRC}/unix && ${MAKE} \
		BIN_INSTALL_DIR=${DESTDIR}${PREFIX}/bin \
		LIB_INSTALL_DIR=${DESTDIR}${PREFIX}/lib \
		CONFIG_INSTALL_DIR=${DESTDIR}${PREFIX}/lib \
		SCRIPT_INSTALL_DIR=${DESTDIR}${PREFIX}/lib/tk${TK_BASEVER} \
		INCLUDE_INSTALL_DIR=${DESTDIR}${PREFIX}/include \
		PRIVATE_INCLUDE_INSTALL_DIR=${DESTDIR}${PREFIX}/include \
		MAN_INSTALL_DIR=${DESTDIR}${PREFIX}/${PKGMANDIR} \
		DEMO_INSTALL_DIR=${DESTDIR}${PREFIX}/lib/tk${TK_BASEVER}/demos \
		install-binaries install-libraries install-headers \
		install-private-headers install-demos
	cd ${DESTDIR}${PREFIX}/bin && ${LN} -fs wish${TK_BASEVER} wish

.include "../../lang/tcl/buildlink3.mk"
.if ${OPSYS} == "NetBSD" && (!empty(PKGSRC_COMPILER:Mclang) || \
    (${MACHINE_ARCH} == "aarch64" && !empty(PKG_OPTIONS:Mbidi)))
.  if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${MACHINE_ARCH} == "aarch64"
PKGREVISION=	3
.  elif ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PKGREVISION=	2
.  else
PKGREVISION=	1
.  endif
.endif

.include "../../mk/bsd.pkg.mk"
