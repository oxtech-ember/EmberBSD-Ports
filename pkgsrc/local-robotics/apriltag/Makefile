# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	apriltag-3.4.5
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/AprilRobotics/apriltag/tar.gz/refs/tags/v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/AprilRobotics/apriltag
COMMENT=	AprilTag visual fiducial detection library
LICENSE=	2-clause-bsd

USE_LANGUAGES=	c
CMAKE_CONFIGURE_ARGS+=	-DBUILD_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_PYTHON_WRAPPER=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib

INSTALLATION_DIRS+=	share/licenses/apriltag
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.md ${DESTDIR}${PREFIX}/share/licenses/apriltag/LICENSE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
