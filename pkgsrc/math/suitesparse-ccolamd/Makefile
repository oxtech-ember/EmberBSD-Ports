# SPDX-License-Identifier: MIT
# Origin: EmberBSD (AI-assisted). Use the CCOLAMD subset of SuiteSparse.
.include "../../math/suitesparse/Makefile.common"
PKGNAME=	${DISTNAME:tl:S/^suitesparse-/suitesparse-ccolamd-/}
DISTINFO_FILE=	${.CURDIR}/../../math/suitesparse/distinfo
PATCHDIR=	${.CURDIR}/../../math/suitesparse/patches

HOMEPAGE=	https://people.engr.tamu.edu/davis/suitesparse.html
COMMENT=	Sparse column ordering and the SuiteSparse configuration library
LICENSE=	modified-bsd

USE_LANGUAGES=	c c++
CMAKE_REQD+=	3.23
CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE_ENABLE_PROJECTS=ccolamd
CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE_REQUIRE_BLAS=OFF
CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE_USE_FORTRAN=OFF
CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE_USE_OPENMP=OFF
CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE_USE_CUDA=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib

INSTALLATION_DIRS+=	share/licenses/${PKGBASE}
post-install:
	${INSTALL_DATA} ${WRKSRC}/CCOLAMD/Doc/License.txt \
	    ${WRKSRC}/SuiteSparse_config/README.txt \
	    ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
