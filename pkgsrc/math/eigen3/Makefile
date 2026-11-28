# $NetBSD: Makefile,v 1.21 2025/08/20 11:35:05 wiz Exp $
# Origin: pkgsrc math/eigen3; EmberBSD (AI-assisted) current Eigen release.

DISTNAME=	eigen-5.0.1
PKGNAME=	${DISTNAME:S/eigen/eigen3/}
CATEGORIES=	math
MASTER_SITES=	${MASTER_SITE_GITLAB:=libeigen/eigen/-/archive/${PKGVERSION_NOREV}/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://libeigen.gitlab.io/
COMMENT=	C++ template library for linear algebra
LICENSE=	mpl-2.0

# Default BLAS/LAPACK outputs are C++ libraries on native Darwin.
.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes" && \
    ${EMBERBSD_NATIVE_CXX_ABI_NAMESPACE:U} == "__ember1"
PKGREVISION=	2
DEPENDS+=	libcxx>=23.1.4nb1:../../lang/libcxx
BUILD_DEFS+=	EMBERBSD_NATIVE_CXX_ABI_NAMESPACE
.else
PKGREVISION=	1
.endif

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++14

# Use the upstream CMake and pkg-config locations: share/eigen3/cmake and
# share/pkgconfig. Whether the package keeps the BLAS and LAPACK libraries
# is an open decision; this recipe keeps the upstream default.

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_EXPORT_PACKAGE_REGISTRY=OFF
CMAKE_CONFIGURE_ARGS+=	-DEIGEN_BUILD_PKGCONFIG=ON
# The release archive's Eigen/Version has an empty prerelease identifier.
# Upstream CMake otherwise supplies "dev" instead of reading that identifier.
CMAKE_CONFIGURE_ARGS+=	-DEIGEN_PRERELEASE_VERSION=

# Keep Eigen's large test graph out of ordinary package builds.  pkgsrc's
# explicit test target uses Eigen's upstream "check" target.
.if !empty(PKGSRC_RUN_TEST:M[yY][eE][sS]) || make(test) || make(retest)
CMAKE_CONFIGURE_ARGS+=	-DEIGEN_BUILD_TESTING=ON
.else
CMAKE_CONFIGURE_ARGS+=	-DEIGEN_BUILD_TESTING=OFF
.endif
TEST_TARGET=	check

INSTALLATION_DIRS+=	share/licenses/eigen3

post-install:
.for name in APACHE BSD MINPACK MPL2 README
	${INSTALL_DATA} ${WRKSRC}/COPYING.${name} \
	    ${DESTDIR}${PREFIX}/share/licenses/eigen3/COPYING.${name}
.endfor

.include "../../devel/cmake/build.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
PKGREVISION=	3	# Require the libc SONAME and reissue the withdrawn AArch64 name.
.endif
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	2	# Reissue: the earlier amd64 name is in a released record.
.endif

.include "../../mk/bsd.pkg.mk"
