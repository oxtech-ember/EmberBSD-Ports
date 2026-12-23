# $NetBSD$

DISTNAME=	OBS-Studio-33.0.3-Sources
PKGNAME=	${DISTNAME:S/-Sources//:tl}
PKGREVISION=	1
CATEGORIES=	multimedia
MASTER_SITES=	${MASTER_SITE_GITHUB:=obsproject/}
GITHUB_PROJECT=	obs-studio
GITHUB_RELEASE=	${PKGVERSION_NOREV}
WRKSRC=		${WRKDIR}/${DISTNAME:tl}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://obsproject.com/
COMMENT=	Record, mix and stream audio and video
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++20
USE_TOOLS+=		pkg-config

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# OBS selects the platform before project() reads the toolchain file.
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_SYSTEM_NAME=${OPSYS}
CMAKE_CONFIGURE_ARGS+=	-DQT_HOST_PATH=${TOOLBASE}/qt6
.endif

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DOBS_VERSION_OVERRIDE=${PKGVERSION_NOREV}
CMAKE_CONFIGURE_ARGS+=	-DENABLE_FRONTEND=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_WAYLAND=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_PULSEAUDIO=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_OSS=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_BROWSER=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_WEBRTC=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_NEW_MPEGTS_OUTPUT=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_SCRIPTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_VLC=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF

.include "../../devel/cmake/build.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../audio/pulseaudio/buildlink3.mk"
.include "../../audio/rnnoise/buildlink3.mk"
.include "../../audio/speexdsp/buildlink3.mk"
.include "../../devel/asio/buildlink3.mk"
.include "../../devel/extra-cmake-modules/buildlink3.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/libuuid/buildlink3.mk"
.include "../../devel/simde/buildlink3.mk"
.include "../../devel/uthash/buildlink3.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../devel/wayland-protocols/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/qr-code-generator/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../multimedia/libva/buildlink3.mk"
.include "../../multimedia/x264/buildlink3.mk"
.include "../../net/qt6-qtwebsockets/buildlink3.mk"
BUILDLINK_API_DEPENDS.websocketpp+=	websocketpp>=0.8.2nb2
.include "../../net/websocketpp/buildlink3.mk"
.include "../../security/mbedtls4/buildlink3.mk"
.include "../../sysutils/pciutils/buildlink3.mk"
.include "../../textproc/jansson/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXcomposite/buildlink3.mk"
.include "../../x11/libXinerama/buildlink3.mk"
.include "../../x11/libXrandr/buildlink3.mk"
.include "../../x11/libdrm/buildlink3.mk"
.include "../../x11/libxcb/buildlink3.mk"
.include "../../x11/libxkbcommon/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
