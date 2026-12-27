# $NetBSD: Makefile,v 1.19 2026/08/18 00:58:42 ktnb Exp $

.include "Makefile.common"
PKGNAME=	${DISTNAME:tl}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://people.engr.tamu.edu/davis/suitesparse.html
COMMENT=	Set of packages for sparse matrices calculation
LICENSE=	gnu-gpl-v2 AND gnu-lgpl-v2

USE_LANGUAGES=	c c++
USE_TOOLS=	pkg-config

CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE_USE_SYSTEM_CCOLAMD=ON
CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE_USE_SYSTEM_SUITESPARSE_CONFIG=ON

CMAKE_CONFIGURE_ARGS+=	-DBLA_PREFER_PKGCONFIG=true
CMAKE_CONFIGURE_ARGS+=	-DBLA_PKGCONFIG_BLAS=${BLAS_PC}

.include "../../devel/cmake/build.mk"
.include "../../mk/blas.buildlink3.mk"
.include "../../math/metis/buildlink3.mk"
.include "../../math/suitesparse-ccolamd/buildlink3.mk"
.include "../../math/mpfr/buildlink3.mk"
.include "../../mk/dlopen.buildlink3.mk"
.include "../../mk/openmp.mk"
.include "../../mk/bsd.pkg.mk"
