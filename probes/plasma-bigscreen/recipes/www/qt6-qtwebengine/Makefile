# $NetBSD: Makefile,v 1.15 2026/09/06 09:04:05 markd Exp $

# WebEngine has its own source release. Keep the common Qt ABI selected.
WEBENGINE_VERSION=	6.140.1
DISTNAME=	qtwebengine-everywhere-src-${WEBENGINE_VERSION}
PKGNAME=	qt6-qtwebengine-${WEBENGINE_VERSION}
PKGREVISION=	1
COMMENT=	Qt6 webengine module
CATEGORIES=	www
LICENSE=	gnu-lgpl-v3 OR gnu-gpl-v2 OR gnu-gpl-v3

CMAKE_GENERATORS_INCOMPATIBLE=	make

NODE_VERSIONS_ACCEPTED=	26

.include "../../x11/qt6-qtbase/Makefile.common"

MASTER_SITES=	https://download.qt.io/official_releases/qtwebengine/${WEBENGINE_VERSION:R}/${WEBENGINE_VERSION}/src/
MASTER_SITES+=	https://ftp.fau.de/qtproject/official_releases/qtwebengine/${WEBENGINE_VERSION:R}/${WEBENGINE_VERSION}/src/
MASTER_SITES+=	https://mirror.accum.se/mirror/qt.io/qtproject/official_releases/qtwebengine/${WEBENGINE_VERSION:R}/${WEBENGINE_VERSION}/src/
# The project version is QT_REPO_MODULE_VERSION from .cmake.conf: 6.140.1.
PLIST_SUBST+=	QTMODULE_VERSION=${WEBENGINE_VERSION}

AUDIOIO=			kikadf-chromium-audioio-v130.0.tar.gz
DISTFILES+=			${DEFAULT_DISTFILES}
DISTFILES+=			${AUDIOIO}
SITES.${AUDIOIO}=		${MASTER_SITE_GITHUB:=kikadf/chromium-audioio/archive/v130.0.tar.gz}
EXTRACT_DIR.${AUDIOIO}=		${WRKSRC}/src/3rdparty/chromium/media/audio/audioio
EXTRACT_OPTS_TAR.${AUDIOIO}=	--strip-components=1

TOOL_DEPENDS+=		gperf>=3.2:../../devel/gperf
TOOL_DEPENDS+=		ninja-build-[0-9]*:../../devel/ninja-build
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && defined(EMBERBSD_WEBENGINE_NODE)
.if empty(EMBERBSD_WEBENGINE_NODE:M/*)
PKG_FAIL_REASON+= "EMBERBSD_WEBENGINE_NODE must be an absolute native executable path"
.endif
# Upstream executes Node and checks its version and 64-bit architecture.
CMAKE_CONFIGURE_ARGS+= -DNodejs_EXECUTABLE=${EMBERBSD_WEBENGINE_NODE:Q}
.else
TOOL_DEPENDS+=		nodejs-[0-9]*:../../lang/nodejs
.endif
TOOL_DEPENDS+=		${PYPKGPREFIX}-html5lib-[0-9]*:../../textproc/py-html5lib

USE_CXX_FEATURES=	c++20
USE_TOOLS+=		bison

UNLIMIT_RESOURCES+=	datasize

EXTRA_CXXFLAGS=		-I${BUILDLINK_DIR}/include/libepoll-shim
EXTRA_CXXFLAGS+=	-I${BUILDLINK_DIR}/include/opus

# Keep fatal link diagnostics. The common profile supplies one GCC runtime.

PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6Pdf.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6PdfQuick.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6PdfWidgets.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6WebEngineCore.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6WebEngineQuick.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6WebEngineQuickDelegatesQml.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6WebEngineWidgets.pc

.include "../../mk/bsd.prefs.mk"

CMAKE_CONFIGURE_ARGS+=		-G Ninja
CMAKE_CONFIGURE_ARGS+=		-DPython3_EXECUTABLE=${PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_pdf_v8=ON
# Cross builds default to embedded mode, which otherwise leaves
# QWebEnginePage::printToPdf() disabled even with Qt PrintSupport.
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_printing_and_pdf=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_proprietary_codecs=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_ffmpeg=OFF
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_icu=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_lcms2=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_libevent=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_libvpx=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_opus=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_minizip=ON
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_zlib=ON
# As pkgsrc abseil is built with FORCE_CXX_STD=c++14 it is incompatible
# with chromium's bundled abseil and therefore so is pkgsrc re2
# so use bundled version
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_re2=OFF
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_kerberos=ON
.if ${OPSYS} == "NetBSD"
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_audioio=ON
.endif
.if ${OPSYS} == "FreeBSD" || ${OPSYS} == "OpenBSD"
CMAKE_CONFIGURE_ARGS+=		-DQT_FEATURE_webengine_system_sndio=ON
.endif

# Leave nested Ninja on the inherited jobserver when CMake uses a worker.
CONFIGURE_ENV+=		NINJAFLAGS=${_CMAKE_JOBS:Q}
MAKE_ENV+=		NINJAFLAGS=${_CMAKE_JOBS:Q}

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Qt requires GN from this exact WebEngine release, including its Qt switches.
# The host subproject runs both at configure time and during Ninja regeneration.
_WEB_HOST_PATH=	${TOOLBASE}/bin:${TOOLBASE}/gnu/bin:${TOOLBASE}/sbin
_WEB_HOST_ENV=	CMAKE_PROGRAM_PATH=${WRKDIR}/gn-host
_WEB_HOST_ENV+=	PKG_CONFIG_HOST=${TOOLBASE}/bin/pkg-config
_WEB_HOST_ENV+=	WEBENGINE_ENV=${SETENV} WEBENGINE_HOST_PATH=${_WEB_HOST_PATH:Q}
_WEB_HOST_ENV+=	WEBENGINE_HOST_CC=${NATIVE_CC:Q} WEBENGINE_HOST_CXX=${NATIVE_CXX:Q}
_WEB_HOST_ENV+=	WEBENGINE_HOST_AR=${NATIVE_AR:Q} WEBENGINE_HOST_RANLIB=${NATIVE_RANLIB:Q}
_WEB_GN_ARGS=	--no-last-commit-position --no-static-libstdc++ --allow-warnings
_WEB_GN_ARGS+=	--cc ${NATIVE_CC:Q} --cxx ${NATIVE_CXX:Q} --ld ${NATIVE_CXX:Q} --ar ${NATIVE_AR:Q}
_WEB_GN_ARGS+=	--out-path ${WRKDIR:Q}/gn-host --qt-version ${WEBENGINE_VERSION}.qtwebengine.qt.io
.if ${NATIVE_OPSYS} == "Darwin"
_WEB_HOST_ENV+=	SDKROOT=${OSX_SDK_PATH:Q} MACOSX_DEPLOYMENT_TARGET=${MACOSX_DEPLOYMENT_TARGET:Q}
_WEB_HOST_ENV+=	WEBENGINE_HOST_LDFLAGS=--ld-path=${NATIVE_LD:Q}
_WEB_GN_ENV=	LDFLAGS=--ld-path=${NATIVE_LD:Q}
_WEB_GN_ARGS+=	--platform darwin --isysroot ${OSX_SDK_PATH:Q}
_WEB_GN_ARGS+=	--osx-architectures ${NATIVE_MACHINE_ARCH:S/aarch64/arm64/} \
		--osx-deployment-target ${MACOSX_DEPLOYMENT_TARGET:Q}
.endif
.if defined(EMBERBSD_BULK_WORKER_CAPACITY)
_WEB_GN_ENV+=	EMBERBSD_BULK_WORKER_CAPACITY=${EMBERBSD_BULK_WORKER_CAPACITY}
.endif
CONFIGURE_ENV+=	${_WEB_HOST_ENV}
MAKE_ENV+=	${_WEB_HOST_ENV}

pre-configure:
	cd ${WRKSRC:Q}/src/3rdparty/gn && \
	${SETENV} -i HOME=${HOME:Q} PATH=${_WEB_HOST_PATH:Q} ${_WEB_HOST_ENV} ${_WEB_GN_ENV:U} \
	    ${TOOL_PYTHONBIN} -B build/gen.py ${_WEB_GN_ARGS}
	${SETENV} -i HOME=${HOME:Q} PATH=${_WEB_HOST_PATH:Q} ${_WEB_HOST_ENV} ${_WEB_GN_ENV:U} \
	    ${_CMAKE_BUILD_TOOL} ${_CMAKE_JOBS} -C ${WRKDIR:Q}/gn-host gn
.endif

CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/dawn/third_party/dxc/utils/buildit/build_llvm
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/fontconfig/src/.gitlab-ci/fedora-cross.sh
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/nearby/src/embedded/build.sh
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/openscreen/src/third_party/protobuf/src/google/protobuf/compiler/zip_output_unittest.sh
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/perfetto/tools/mm_events
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/protobuf/post_process_dist.sh
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/protobuf/src/google/protobuf/compiler/zip_output_unittest.sh
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/xdg-utils/scripts/xdg-terminal
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/third_party/xdg-utils/scripts/xdg-terminal.in
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/v8/tools/cppgc/export_to_github.sh
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/v8/tools/cppgc/test_cmake.sh
CHECK_PORTABILITY_SKIP+=	src/3rdparty/chromium/v8/tools/profiling/run-llprof.sh

# NSS loads this module at run time. A Qt application may have no NSS
# search path of its own, even though libQt6WebEngineCore links libnss3.
SUBST_CLASSES+=		nssroots
SUBST_STAGE.nssroots=	pre-configure
SUBST_MESSAGE.nssroots=	Resolve the root certificate module from devel/nss
SUBST_FILES.nssroots=	src/3rdparty/chromium/crypto/nss_util.cc
SUBST_SED.nssroots=	-e 's,"libnssckbi\.so","${PREFIX}/lib/nss/libnssckbi.so",'

SUBST_CLASSES+=		path
SUBST_STAGE.path=	pre-configure
SUBST_MESSAGE.path=	Fixing pathes
SUBST_FILES.path+=	src/3rdparty/chromium/base/base_paths_posix.cc
SUBST_FILES.path+=	src/3rdparty/chromium/base/process/process_handle_openbsd.cc
SUBST_FILES.path+=	src/3rdparty/chromium/build/rust/rust_bindgen.gni
SUBST_FILES.path+=	src/3rdparty/chromium/build/rust/rust_bindgen_generator.gni
SUBST_FILES.path+=	src/3rdparty/chromium/chrome/common/chrome_paths.cc
SUBST_FILES.path+=	src/3rdparty/chromium/components/policy/core/common/policy_paths.cc
SUBST_FILES.path+=	src/3rdparty/chromium/sandbox/policy/openbsd/sandbox_openbsd.cc
SUBST_FILES.path+=	src/3rdparty/chromium/services/device/hid/hid_service_freebsd.cc
SUBST_FILES.path+=	src/3rdparty/chromium/services/device/time_zone_monitor/time_zone_monitor_linux.cc
SUBST_FILES.path+=	src/3rdparty/chromium/third_party/fontconfig/include/meson-config.h
SUBST_FILES.path+=	src/3rdparty/chromium/third_party/perfetto/src/base/utils.cc
#SUBST_FILES.path+=	src/3rdparty/chromium/ui/qt/qt.gni
SUBST_FILES.path+=	src/3rdparty/chromium/v8/tools/run-paxctl.py
SUBST_FILES.path+=	src/3rdparty/chromium/v8/tools/run.py
SUBST_FILES.path+=	src/core/CMakeLists.txt
SUBST_FILES.path+=	src/pdf/CMakeLists.txt
SUBST_VARS.path+=	PREFIX PKG_SYSCONFBASE VARBASE QTDIR X11BASE PYTHONBIN EXTRA_CXXFLAGS WRKSRC

NOT_PAX_MPROTECT_SAFE+=	qt6/libexec/QtWebEngineProcess

.include "options.mk"

BUILDLINK_FNAME_TRANSFORM.minizip-ng+=	-e "s|/include/minizip-ng/|/include/minizip/|"
.include "../../archivers/minizip-ng/buildlink3.mk"
.if ${OPSYS} != "Darwin"
.include "../../audio/alsa-lib/buildlink3.mk"
.endif
.include "../../audio/libopus/buildlink3.mk"
.if ${OPSYS} == "Darwin" || ${OPSYS} == "Linux" || ${OPSYS} == "NetBSD"
.include "../../devel/libexecinfo/buildlink3.mk"
.endif
.include "../../devel/libepoll-shim/buildlink3.mk"
.include "../../devel/libevent/buildlink3.mk"
.include "../../devel/nss/buildlink3.mk"
# chromium insists on using its own protobuf
# so don't include here as versions must match
#.include "../../devel/protobuf/buildlink3.mk"
#.include "../../devel/re2/buildlink3.mk"
.include "../../devel/snappy/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
#.include "../../mk/jpeg.buildlink3.mk"
.include "../../graphics/lcms2/buildlink3.mk"
.include "../../graphics/libwebp/buildlink3.mk"
.include "../../graphics/openjpeg/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
PYTHON_FOR_BUILD_ONLY=  tool
.include "../../lang/python/batteries-included.mk"
.include "../../lang/python/tool.mk"
.include "../../multimedia/libvpx/buildlink3.mk"
.include "../../multimedia/openh264/buildlink3.mk"
.include "../../sysutils/pciutils/buildlink3.mk"
.include "../../sysutils/pciutils/libname.mk"
# Use -lpciutils instead of -lpci for pkgsrc.
BUILDLINK_TRANSFORM+=   l:pci:${PCIUTILS_LIBNAME}
.include "../../textproc/icu/buildlink3.mk"
.include "../../textproc/jsoncpp/buildlink3.mk"
# needs libxml2 built with icu option, which is not default in pkgsrc
#.include "../../textproc/libxml2/buildlink3.mk"
.include "../../textproc/libxslt/buildlink3.mk"
.if ${OPSYS} != "Darwin"
.include "../../x11/libdrm/buildlink3.mk"
.include "../../x11/libXcomposite/buildlink3.mk"
.include "../../x11/libXtst/buildlink3.mk"
.include "../../x11/libxkbfile/buildlink3.mk"
.endif
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../geography/qt6-qtpositioning/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../www/qt6-qtwebchannel/buildlink3.mk"
.include "../../mk/atomic64.mk"
.include "../../mk/bsd.pkg.mk"
