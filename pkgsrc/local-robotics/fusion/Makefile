# SPDX-License-Identifier: MIT
# Origin: EmberBSD (AI-assisted), based on the x-io Technologies release.
DISTNAME= Fusion-1.3.4
PKGNAME= ${DISTNAME:tl}
CATEGORIES= devel
MASTER_SITES= -https://codeload.github.com/xioTechnologies/Fusion/tar.gz/refs/tags/v${PKGVERSION_NOREV}
WRKSRC= ${WRKDIR}/Fusion-${PKGVERSION_NOREV}

HOMEPAGE= https://github.com/xioTechnologies/Fusion
COMMENT= Orientation estimation from inertial and magnetic sensors
LICENSE= mit

USE_LANGUAGES= c
USE_CC_FEATURES= c99
CMAKE_REQD+= 3.16
CMAKE_CONFIGURE_ARGS+= -S ${FILESDIR}
CMAKE_CONFIGURE_ARGS+= -DFUSION_VERSION=${PKGVERSION_NOREV}
CMAKE_CONFIGURE_ARGS+= -DFUSION_SOURCE=${WRKSRC}/Fusion
CMAKE_CONFIGURE_ARGS+= -DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+= -DBUILD_SHARED_LIBS=ON

INSTALLATION_DIRS+= share/licenses/fusion

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.md ${DESTDIR}${PREFIX}/share/licenses/fusion/LICENSE
	${SED} -e 's,@VERSION@,${PKGVERSION_NOREV},g' ${FILESDIR}/SOURCE > ${DESTDIR}${PREFIX}/share/licenses/fusion/SOURCE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
