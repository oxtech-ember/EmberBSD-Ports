# $NetBSD$

PKGNAME=		${DISTNAME:S/xbmc/kodi-tools/:S/-Omega//}
.include "../../multimedia/kodi/Makefile.common"

COMMENT=		Native schema and texture generators for Kodi

USE_TOOLS+=		pkg-config
CONFIGURE_DIR=		tools/depends/native/emberbsd
CMAKE_CONFIGURE_ARGS+=	-DKODI_SOURCE_DIR:PATH=${WRKSRC}
CMAKE_CONFIGURE_ARGS+=	-DNATIVEPREFIX:PATH=${BUILDLINK_DIR}

post-extract:
	${MKDIR} ${WRKSRC}/${CONFIGURE_DIR}
	${CP} ${FILESDIR}/CMakeLists.txt ${WRKSRC}/${CONFIGURE_DIR}/

.include "../../devel/cmake/build.mk"
.include "../../archivers/lzo/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/giflib/buildlink3.mk"
.include "../../graphics/libjpeg-turbo/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
