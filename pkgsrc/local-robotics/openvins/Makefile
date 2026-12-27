# $NetBSD$
# Origin: EmberBSD (AI-assisted), based on OpenVINS.

DISTNAME= openvins-2.7
CATEGORIES= local-robotics
PATCH_STRIP= -p1
MASTER_SITES= -https://codeload.github.com/rpng/open_vins/tar.gz/93adc241390d13e99232652cf05cbe18a93c7bea
WRKSRC= ${WRKDIR}/open_vins-93adc241390d13e99232652cf05cbe18a93c7bea

HOMEPAGE= https://github.com/rpng/open_vins
COMMENT= Visual inertial odometry estimator
LICENSE= gnu-gpl-v3 AND mit

USE_LANGUAGES= c c++
USE_CXX_FEATURES= c++17
CMAKE_REQD+= 3.16
CONFIGURE_DIR= ov_msckf
CMAKE_CONFIGURE_ARGS+= -DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+= -DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+= -DENABLE_ROS=OFF
CMAKE_CONFIGURE_ARGS+= -DENABLE_ARUCO_TAGS=OFF
CMAKE_CONFIGURE_ARGS+= -DCMAKE_DISABLE_FIND_PACKAGE_catkin=ON
CMAKE_CONFIGURE_ARGS+= -DCMAKE_DISABLE_FIND_PACKAGE_ament_cmake=ON
CXXFLAGS+= -include cassert

# The upstream tarball includes 376 MiB of unused sample datasets.
EXTRACT_OPTS_TAR.${DISTNAME}${EXTRACT_SUFX}= \
	--exclude=open_vins-*/ov_data/*

INSTALLATION_DIRS+= lib/cmake/OpenVINS share/licenses/openvins

post-install:
	${SED} -e 's/@VERSION@/${PKGVERSION_NOREV}/g' \
	    -e 's/@MAJOR@/${PKGVERSION_NOREV:C/\..*//}/g' \
	    ${FILESDIR}/OpenVINSConfigVersion.cmake > ${WRKDIR}/OpenVINSConfigVersion.cmake
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/openvins/LICENSE
	${INSTALL_DATA} ${WRKSRC}/ov_core/src/plot/LICENSE ${DESTDIR}${PREFIX}/share/licenses/openvins/matplotlibcpp-LICENSE
	${INSTALL_DATA} ${FILESDIR}/SOURCE ${DESTDIR}${PREFIX}/share/licenses/openvins/SOURCE
	${INSTALL_DATA} ${FILESDIR}/OpenVINSConfig.cmake ${DESTDIR}${PREFIX}/lib/cmake/OpenVINS/OpenVINSConfig.cmake
	${INSTALL_DATA} ${WRKDIR}/OpenVINSConfigVersion.cmake ${DESTDIR}${PREFIX}/lib/cmake/OpenVINS/OpenVINSConfigVersion.cmake

.include "../../devel/cmake/build.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../math/ceres-solver/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
