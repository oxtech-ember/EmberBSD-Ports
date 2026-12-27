# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	libccd-2.1
CATEGORIES=	math
MASTER_SITES=	-https://codeload.github.com/danfis/libccd/tar.gz/refs/tags/v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/danfis/libccd
COMMENT=	Collision detection between convex shapes
LICENSE=	modified-bsd

USE_LANGUAGES=	c c++
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_DOCUMENTATION=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DOUBLE_PRECISION=ON
# Let the consumer toolchain select libm from its target sysroot.
CMAKE_CONFIGURE_ARGS+=	-DLIBM_LIBRARY:STRING=m

INSTALLATION_DIRS+=	share/licenses/libccd
post-install:
	${MV} ${DESTDIR}${PREFIX}/share/doc/ccd/BSD-LICENSE ${DESTDIR}${PREFIX}/share/licenses/libccd/LICENSE
	${PRINTF} '%s\n' ${HOMEPAGE:Q} ${PKGVERSION_NOREV:Q} > ${WRKDIR}/SOURCE
	${INSTALL_DATA} ${WRKDIR}/SOURCE ${DESTDIR}${PREFIX}/share/licenses/libccd/SOURCE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
