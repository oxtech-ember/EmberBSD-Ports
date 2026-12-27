# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	cyclonedds-11.1.1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/eclipse-cyclonedds/cyclonedds/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/eclipse-cyclonedds/cyclonedds
COMMENT=	Eclipse Cyclone DDS shared libraries and headers
LICENSE=	epl-v2.0

USE_LANGUAGES=	c c++
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DBUILD_IDLC=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_DDSPERF=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_SSL=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_SECURITY=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_TYPELIB=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_TOPIC_DISCOVERY=ON
INSTALLATION_DIRS+=	share/licenses/${PKGBASE}

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${WRKSRC}/NOTICE.md ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/

.include "../../devel/cmake/build.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
