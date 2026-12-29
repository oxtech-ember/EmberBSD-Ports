# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ORB_SLAM3-1.0
PKGNAME=	orb-slam3-1.0.0
CATEGORIES=	local-robotics
MASTER_SITES=	-https://codeload.github.com/UZ-SLAMLab/ORB_SLAM3/tar.gz/refs/tags/v1.0-release

DBOW2_LICENSE=	DBoW2-LICENSE.txt
DLIB_LICENSE=	DLib-LICENSE.txt
DISTFILES=	${DISTNAME}${EXTRACT_SUFX} ${DBOW2_LICENSE} ${DLIB_LICENSE}
EXTRACT_ONLY=	${DISTNAME}${EXTRACT_SUFX}
SITES.${DBOW2_LICENSE}=	-https://raw.githubusercontent.com/dorian3d/DBoW2/3924753db6145f12618e7de09b7e6b258db93c6e/LICENSE.txt
SITES.${DLIB_LICENSE}=	-https://raw.githubusercontent.com/dorian3d/DLib/16ceae3e5e6bfcc67d52297f1b0ce9c0072bb0d4/LICENSE.txt

WRKSRC=		${WRKDIR}/ORB_SLAM3-1.0-release
HOMEPAGE=	https://github.com/UZ-SLAMLab/ORB_SLAM3
COMMENT=	Headless visual and visual-inertial SLAM library
LICENSE=	gnu-gpl-v3

USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++17
USE_TOOLS+=	tar
CMAKE_BUILD_TYPE=	Release
CMAKE_CONFIGURE_ARGS+=	-DORB_SOURCE:PATH=${WRKSRC}
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POSITION_INDEPENDENT_CODE:BOOL=ON

INSTALLATION_DIRS+=	share/orb-slam3/licenses

do-extract:
	${MKDIR} ${WRKSRC}
	${TAR} -xzf ${DISTDIR}/${DISTNAME}${EXTRACT_SUFX} -C ${WRKDIR} \
		ORB_SLAM3-1.0-release/src \
		ORB_SLAM3-1.0-release/include \
		ORB_SLAM3-1.0-release/Thirdparty \
		ORB_SLAM3-1.0-release/Vocabulary \
		ORB_SLAM3-1.0-release/Examples/RGB-D \
		ORB_SLAM3-1.0-release/LICENSE \
		ORB_SLAM3-1.0-release/Dependencies.md \
		ORB_SLAM3-1.0-release/README.md \
		ORB_SLAM3-1.0-release/Changelog.md \
		ORB_SLAM3-1.0-release/CMakeLists.txt

post-extract:
	${CP} ${FILESDIR}/CMakeLists.txt ${WRKSRC}/CMakeLists.txt
	${CP} ${FILESDIR}/ORB_SLAM3Config.cmake.in ${WRKSRC}/ORB_SLAM3Config.cmake.in
	${TAR} -xzf ${WRKSRC}/Vocabulary/ORBvoc.txt.tar.gz -C ${WRKSRC}/Vocabulary

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/orb-slam3/licenses/ORB-SLAM3-GPL-3.0
	${INSTALL_DATA} ${WRKSRC}/Thirdparty/g2o/license-bsd.txt ${DESTDIR}${PREFIX}/share/orb-slam3/licenses/g2o-BSD
	${INSTALL_DATA} ${WRKSRC}/Thirdparty/Sophus/LICENSE.txt ${DESTDIR}${PREFIX}/share/orb-slam3/licenses/Sophus-MIT
	${INSTALL_DATA} ${DISTDIR}/${DBOW2_LICENSE} ${DESTDIR}${PREFIX}/share/orb-slam3/licenses/${DBOW2_LICENSE}
	${INSTALL_DATA} ${DISTDIR}/${DLIB_LICENSE} ${DESTDIR}${PREFIX}/share/orb-slam3/licenses/${DLIB_LICENSE}
	${INSTALL_DATA} ${FILESDIR}/LICENSE ${DESTDIR}${PREFIX}/share/orb-slam3/licenses/EmberBSD-MIT
	${INSTALL_DATA} ${WRKSRC}/Dependencies.md ${DESTDIR}${PREFIX}/share/orb-slam3/Dependencies.md
	${INSTALL_DATA} ${FILESDIR}/PROVENANCE.md ${DESTDIR}${PREFIX}/share/orb-slam3/PROVENANCE.md

.include "../../devel/cmake/build.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
