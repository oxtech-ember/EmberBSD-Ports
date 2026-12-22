# $NetBSD$

DISTNAME=	OndselSolver-${ONDSELSOLVER_COMMIT}
PKGNAME=	ondselsolver-1.0.1.20260919
CATEGORIES=	devel cad
MASTER_SITES=	https://github.com/FreeCAD/OndselSolver/archive/
DIST_SUBDIR=	freecad
DISTFILES=	${ONDSELSOLVER_COMMIT}.tar.gz

ONDSELSOLVER_COMMIT=	4be80eef02a3486cda0d78f3ccbb308d207a9639
WRKSRC=		${WRKDIR}/OndselSolver-${ONDSELSOLVER_COMMIT}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/FreeCAD/OndselSolver
COMMENT=	Assembly constraints and multibody dynamics solver used by FreeCAD
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=	c c++
CMAKE_CONFIGURE_ARGS+=	-DONDSELSOLVER_BUILD_TESTS:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DONDSELSOLVER_BUILD_EXE:BOOL=OFF

post-install:
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/lib/cmake/OndselSolver
	${INSTALL_DATA} ${FILESDIR}/OndselSolverConfig.cmake ${DESTDIR}${PREFIX}/lib/cmake/OndselSolver/
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/share/licenses/ondselsolver
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/ondselsolver/

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
