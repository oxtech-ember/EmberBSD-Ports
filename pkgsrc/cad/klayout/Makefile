# $NetBSD: Makefile,v 1.109 2026/09/02 19:01:04 wiz Exp $

DISTNAME=	klayout-0.30.14
PKGREVISION=	1
CATEGORIES=	cad
MASTER_SITES=	https://www.klayout.org/downloads/source/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.klayout.de/
COMMENT=	Simple GDS and OASIS file viewer and Editor
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=	c c++
USE_TOOLS+=	gmake bash pax perl

CXXFLAGS+=		-Wno-template-id-cdtor

CHECK_SHLIBS_SKIP+=	lib/klayout/plugins/streamers/*/unit_tests/* \
			lib/klayout/plugins/tools/net_tracer/unit_tests/*

BUILDLINK_TRANSFORM.NetBSD+=	rm:-ldl

AUTO_MKDIRS=		yes
INSTALL_BINDIR=		${DESTDIR}${PREFIX}/bin
INSTALL_LIBDIR=		${DESTDIR}${PREFIX}/lib/klayout
REL_DIR=		bin-release
PLUGINS_DIRS=		db_plugins lay_plugins pymod

PLIST_SUBST+=		PKGVERSION_MAJOR_MINOR=${PKGVERSION_NOREV:C/([0-9]+\.[0-9]+)[.0-9]*/\1/}

.include "../../mk/bsd.prefs.mk"

# Let pkgsrc run the generated makefiles through the shared jobserver.
BUILD_DIRS=	build-release
MAKE_PROGRAM=	${GMAKE}

pre-build:
	cd ${WRKSRC} && ${MKDIR} ${REL_DIR} && \
	${PKGSRC_SETENV} ${MAKE_ENV} ${BASH} build.sh \
	-python ${TOOL_PYTHONBIN} \
	-pyinc ${BUILDLINK_DIR}/include/python${PYVERSSUFFIX} \
	-pylib ${BUILDLINK_DIR}/lib/libpython${PYVERSSUFFIX}.so \
	-pyextsuffix .${PYSOABISUFFIX} \
	-qmake "${QT6_QMAKE}" \
	-ruby ${TOOLBASE}/bin/${RUBY_NAME} \
	-rbinc ${BUILDLINK_DIR}/${RUBY_INC} \
	-rbinc2 ${BUILDLINK_DIR}/${RUBY_ARCHINC} \
	-rblib ${BUILDLINK_DIR}/lib/libruby${RUBY_SUFFIX}.so \
	-dry-run -build build-release \
	-prefix ${REL_DIR} \
	-rpath ${PREFIX}/lib/klayout

do-install:
	cd ${WRKSRC}/build-release && ${PKGSRC_SETENV} ${MAKE_ENV} ${GMAKE} install
	cd ${WRKSRC}/${REL_DIR} && \
	${PAX} -wr libklayout* ${PLUGINS_DIRS} ${INSTALL_LIBDIR}
	${INSTALL_PROGRAM} ${WRKSRC}/${REL_DIR}/strm* \
		${INSTALL_BINDIR}
	${INSTALL_PROGRAM} ${WRKSRC}/${REL_DIR}/klayout \
		${INSTALL_BINDIR}

.include "../../devel/libgit2/buildlink3.mk"
PY_PATCHPLIST=	yes
.include "../../lang/python/pyversion.mk"
.include "../../lang/python/extension.mk"
.include "../../lang/ruby/buildlink3.mk"
TOOL_DEPENDS+=	${RUBY_NAME}-[0-9]*:../../lang/${RUBY_NAME}
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../devel/qt6-qt5compat/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
