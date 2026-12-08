# $NetBSD$
DISTNAME= libyuv-71532fdadc99176c54241cc23b54e47d9371104c
PKGNAME= libyuv-0.0.1990
CATEGORIES= multimedia
MASTER_SITES= -https://gitlab.com/chromiumsrc/libyuv/-/archive/71532fdadc99176c54241cc23b54e47d9371104c/libyuv-71532fdadc99176c54241cc23b54e47d9371104c.tar.gz
HOMEPAGE= https://chromium.googlesource.com/libyuv/libyuv/
COMMENT= Image conversion and scaling library
LICENSE= modified-bsd

USE_LANGUAGES= c c++
CMAKE_CONFIGURE_ARGS+= -DUNIT_TEST=OFF
INSTALLATION_DIRS+= include/libyuv lib share/licenses/libyuv
do-install:
	${INSTALL_DATA} ${WRKSRC}/include/libyuv.h ${DESTDIR}${PREFIX}/include/
	${INSTALL_DATA} ${WRKSRC}/include/libyuv/*.h ${DESTDIR}${PREFIX}/include/libyuv/
	${INSTALL_LIB} ${WRKSRC}/${CMAKE_BUILD_DIR}/libyuv.${SHLIB_EXT} ${DESTDIR}${PREFIX}/lib/
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${WRKSRC}/AUTHORS ${WRKSRC}/PATENTS ${DESTDIR}${PREFIX}/share/licenses/libyuv/
.include "../../mk/jpeg.buildlink3.mk"
.include "../../devel/cmake/build.mk"

.include "../../mk/bsd.pkg.mk"
