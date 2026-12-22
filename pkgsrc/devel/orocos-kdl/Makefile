# $NetBSD$

DISTNAME=	orocos_kinematics_dynamics-1.5.4
PKGNAME=	${DISTNAME:S/orocos_kinematics_dynamics/orocos-kdl/}
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=orocos/}
GITHUB_PROJECT=	orocos_kinematics_dynamics
GITHUB_TAG=	${PKGVERSION_NOREV}
DIST_SUBDIR=	orocos-kdl
WRKSRC=		${WRKDIR}/${DISTNAME}/orocos_kdl

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/orocos/orocos_kinematics_dynamics
COMMENT=	Kinematics and dynamics library
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=	c c++

CMAKE_CONFIGURE_ARGS+=	-DENABLE_TESTS:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_EXAMPLES:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DOROCOSKDL_ENABLE_RPATH:BOOL=OFF

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"

.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
