# $NetBSD$

DISTNAME=	mumble-1.5.939
PKGREVISION=	1
CATEGORIES=	chat audio
MASTER_SITES=	https://github.com/mumble-voip/mumble/releases/download/v${PKGVERSION_NOREV}/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.mumble.info/
COMMENT=	Low latency voice chat software
LICENSE=	modified-bsd

USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config gmake
USE_CXX_FEATURES+=	c++17

EGDIR=			share/examples/mumble
PKG_SYSCONFSUBDIR=	mumble
CONF_FILES+=		${PREFIX}/${EGDIR}/mumble-server.ini ${PKG_SYSCONFDIR}/mumble-server.ini

CMAKE_CONFIGURE_ARGS+=	-DMUMBLE_INSTALL_SYSCONFDIR:STRING=${EGDIR}
CMAKE_CONFIGURE_ARGS+=	-Dwarnings-as-errors=off
CMAKE_CONFIGURE_ARGS+=	-Dpackaging=off
CMAKE_CONFIGURE_ARGS+=	-DBUILD_NUMBER:STRING=${PKGVERSION_NOREV:C/.*\.//}
CMAKE_CONFIGURE_ARGS+=	-Dtests=off
CMAKE_CONFIGURE_ARGS+=	-Doverlay=off
CMAKE_CONFIGURE_ARGS+=	-Doverlay-xcompile=off
CMAKE_CONFIGURE_ARGS+=	-Dg15=off
CMAKE_CONFIGURE_ARGS+=	-Dice=off
CMAKE_CONFIGURE_ARGS+=	-Dzeroconf=off
CMAKE_CONFIGURE_ARGS+=	-Djackaudio=off
CMAKE_CONFIGURE_ARGS+=	-Dportaudio=off
CMAKE_CONFIGURE_ARGS+=	-Dbundled-speex=off
CMAKE_CONFIGURE_ARGS+=	-Dbundled-json=off
CMAKE_CONFIGURE_ARGS+=	-Dbundled-gsl=off

CHECK_PORTABILITY_SKIP+=	3rdparty/opus-src/doc/build_draft.sh

.include "../../devel/cmake/build.mk"
.include "../../audio/libopus/buildlink3.mk"
.include "../../audio/libsndfile/buildlink3.mk"
.include "../../audio/speex/buildlink3.mk"
.include "../../audio/speexdsp/buildlink3.mk"
.include "../../archivers/bzip2/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/microsoft-gsl/buildlink3.mk"
.include "../../devel/poco/buildlink3.mk"
.include "../../devel/protobuf/buildlink3.mk"
.include "../../devel/protobuf/host-protoc.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../x11/libXi/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../mk/oss.buildlink3.mk"

.if ${OSS_TYPE} != "none"
LDFLAGS+=	${LIBOSSAUDIO}
CMAKE_CONFIGURE_ARGS+=	-Doss=on
.else
CMAKE_CONFIGURE_ARGS+=	-Doss=off
.endif

.include "../../mk/bsd.pkg.mk"
