# Kodi 21.3 Omega, adapted for the EmberBSD pkgsrc cross build.

DISTNAME=		xbmc-21.3-Omega
PKGNAME=		${DISTNAME:S/xbmc/kodi/:S/-Omega//}
GITHUB_PROJECT=		xbmc
GITHUB_TAG=		${DISTNAME:S/^xbmc-//}
CATEGORIES=		multimedia
MASTER_SITES=		${MASTER_SITE_GITHUB:=xbmc/}
LICENSE=		gnu-gpl-v2

MAINTAINER=		pkgsrc-users@NetBSD.org
HOMEPAGE=		https://kodi.tv/
COMMENT=		Media center and entertainment hub

USE_LANGUAGES=		c c++
USE_TOOLS+=		gmake pkg-config
USE_CXX_FEATURES+=	c++17
USE_LIBTOOL=		yes
PATCH_STRIP=		-p1

# Kodi invokes the native flatc generator. Python bindings are disabled so
# the UI and playback build do not need the separate Groovy/Java codegen chain.
.include "../../devel/flatbuffers/host-flatc.mk"

CMAKE_CONFIGURE_ARGS+=	-DCORE_PLATFORM_NAME:STRING=X11
CMAKE_CONFIGURE_ARGS+=	-DAPP_RENDER_SYSTEM:STRING=gl
CMAKE_CONFIGURE_ARGS+=	-DNATIVEPREFIX:PATH=${TOOLBASE}
CMAKE_CONFIGURE_ARGS+=	-DMAKE_EXECUTABLE:FILEPATH=${TOOLBASE}/bin/gmake
CMAKE_CONFIGURE_ARGS+=	-DAUTORECONF:FILEPATH=${TOOLBASE}/bin/autoreconf
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_CROSSGUID=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_FSTRCMP=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_FFMPEG=OFF
CMAKE_CONFIGURE_ARGS+=	-DFFMPEG_PATH:PATH=${BUILDLINK_DIR}
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_FMT=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_FLATBUFFERS=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_PCRE2=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_RapidJSON=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_SPDLOG=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_TAGLIB=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_TINYXML2=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_INTERNAL_KISSFFT=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_OPTICAL=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DVDCSS=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_PYTHON=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_UPNP=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_AIRTUNES=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_EVENTCLIENTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_DOCDIR=share/kodi/doc

# Keep the launchers, executable and desktop integration mandatory. Add only
# Kodi's own module, SDK and data trees to the package manifest.
GENERATE_PLIST+=	cd ${DESTDIR}${PREFIX} && \
			${FIND} include/kodi lib/kodi share/kodi \
			! -type d ! -path lib/kodi/kodi-x11 -print | ${SORT};
CMAKE_CONFIGURE_ARGS+=	-DGIT_VERSION=${GITHUB_TAG}

.include "../../audio/taglib/buildlink3.mk"
.include "../../converters/fribidi/buildlink3.mk"
.include "../../converters/libiconv/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../devel/fstrcmp/buildlink3.mk"
.include "../../devel/flatbuffers/buildlink3.mk"
.include "../../devel/libcrossguid/buildlink3.mk"
.include "../../multimedia/libdvdnav/buildlink3.mk"
.include "../../multimedia/libdvdread/buildlink3.mk"
.include "../../devel/libuuid/buildlink3.mk"
.include "../../devel/pcre2/buildlink3.mk"
.include "../../devel/spdlog/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../fonts/harfbuzz/buildlink3.mk"
.include "../../graphics/exiv2/buildlink3.mk"
.include "../../graphics/giflib/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../misc/libcdio/buildlink3.mk"
.include "../../math/kissfft/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../multimedia/libass/buildlink3.mk"
.include "../../textproc/expat/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../textproc/tinyxml/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../archivers/lzo/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../x11/libXrandr/buildlink3.mk"
.include "../../x11/libdrm/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
