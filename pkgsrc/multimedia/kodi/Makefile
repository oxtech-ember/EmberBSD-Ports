# $NetBSD$

PKGNAME=		${DISTNAME:S/xbmc/kodi/:S/-Omega//}
PKGREVISION=		2
.include "Makefile.common"

COMMENT=		Media center and entertainment hub

USE_TOOLS+=		gmake pkg-config
USE_LIBTOOL=		yes

# Kodi invokes the native flatc generator. Python bindings are disabled so
# the UI and playback build do not need the separate Groovy/Java codegen chain.
.include "../../devel/flatbuffers/host-flatc.mk"

TOOL_DEPENDS+=		kodi-tools-${PKGVERSION_NOREV}{,nb*}:../../multimedia/kodi-tools
CMAKE_CONFIGURE_ARGS+=	-DWITH_TEXTUREPACKER:FILEPATH=${TOOLBASE}/bin/TexturePacker
CMAKE_CONFIGURE_ARGS+=	-DWITH_JSONSCHEMABUILDER:FILEPATH=${TOOLBASE}/bin/JsonSchemaBuilder
CMAKE_CONFIGURE_ARGS+=	-DFLATBUFFERS_FLATC_EXECUTABLE:FILEPATH=${FLATC_FOR_BUILD}
CMAKE_CONFIGURE_ARGS+=	-DFFMPEG_INCLUDE_DIRS:PATH=${BUILDLINK_DIR}/${BUILDLINK_INCDIRS.ffmpeg9:[1]}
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
CMAKE_CONFIGURE_ARGS+=	-DENABLE_CCACHE=OFF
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

# On case-insensitive build volumes xbmc/LangInfo.h shadows <langinfo.h>
# in the target C++ library. Keep both headers usable on every host.
post-patch:
	${MV} ${WRKSRC}/xbmc/LangInfo.h ${WRKSRC}/xbmc/KodiLangInfo.h

SUBST_CLASSES+=		langinfo
SUBST_STAGE.langinfo=	pre-configure
SUBST_SED.langinfo=	-e 's/LangInfo[.]h/KodiLangInfo.h/g'
SUBST_FILES.langinfo=	xbmc/CMakeLists.txt \
	xbmc/LangInfo.cpp \
	xbmc/XBDateTime.cpp \
	xbmc/addons/AddonManager.cpp \
	xbmc/addons/LanguageResource.cpp \
	xbmc/addons/addoninfo/AddonInfo.cpp \
	xbmc/addons/addoninfo/AddonInfoBuilder.cpp \
	xbmc/addons/gui/GUIWindowAddonBrowser.cpp \
	xbmc/addons/interfaces/General.cpp \
	xbmc/addons/settings/AddonSettings.cpp \
	xbmc/application/Application.cpp \
	xbmc/cores/VideoPlayer/DVDInputStreams/DVDInputStreamBluray.cpp \
	xbmc/cores/VideoPlayer/DVDInputStreams/DVDInputStreamNavigator.cpp \
	xbmc/cores/VideoPlayer/VideoPlayer.cpp \
	xbmc/filesystem/BlurayDirectory.cpp \
	xbmc/guilib/guiinfo/SystemGUIInfo.cpp \
	xbmc/guilib/guiinfo/WeatherGUIInfo.cpp \
	xbmc/interfaces/json-rpc/ApplicationOperations.cpp \
	xbmc/interfaces/legacy/ModuleXbmc.cpp \
	xbmc/music/MusicDatabase.cpp \
	xbmc/platform/darwin/speech/SpeechRecognitionDarwin.mm \
	xbmc/platform/linux/input/LibInputKeyboard.cpp \
	xbmc/settings/AdvancedSettings.cpp \
	xbmc/settings/Settings.cpp \
	xbmc/test/TestDateTime.cpp \
	xbmc/utils/CharsetConverter.cpp \
	xbmc/utils/CharsetDetection.cpp \
	xbmc/utils/LangCodeExpander.cpp \
	xbmc/utils/SortUtils.cpp \
	xbmc/utils/StreamDetails.cpp \
	xbmc/utils/StringUtils.cpp \
	xbmc/utils/XBMCTinyXML.cpp \
	xbmc/video/dialogs/GUIDialogSubtitles.cpp \
	xbmc/weather/GUIWindowWeather.cpp \
	xbmc/weather/WeatherJob.cpp \
	xbmc/weather/WeatherManager.cpp \
	xbmc/windowing/wayland/InputProcessorKeyboard.cpp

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
.include "../../multimedia/libudfread/buildlink3.mk"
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
.include "../../textproc/rapidjson/buildlink3.mk"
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
