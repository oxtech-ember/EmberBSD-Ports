# Upstream release archive contains the AOSP platform-tools sources and
# nmeum/android-tools CMake packaging layer.
DISTNAME= android-tools-37.0.1
PKGREVISION= 1
EXTRACT_SUFX= .tar.xz
CATEGORIES= devel
MASTER_SITES= ${MASTER_SITE_GITHUB:=nmeum/}
GITHUB_PROJECT= android-tools
GITHUB_RELEASE= ${PKGVERSION_NOREV}

MAINTAINER= pkgsrc-users@NetBSD.org
HOMEPAGE= https://github.com/nmeum/android-tools
COMMENT= Android Debug Bridge and Fastboot command-line tools
LICENSE= apache-2.0 AND 2-clause-bsd

USE_LANGUAGES= c c++
USE_CXX_FEATURES= c++20
USE_TOOLS+= pkg-config

# This is a source-only package. Compile its patched sources for the target.
TOOL_DEPENDS+= boringssl-[0-9]*:../../security/boringssl

CMAKE_CONFIGURE_ARGS+= -DANDROID_TOOLS_PATCH_VENDOR=OFF
CMAKE_CONFIGURE_ARGS+= -DANDROID_TOOLS_USE_BUNDLED_FMT=OFF
CMAKE_CONFIGURE_ARGS+= -DANDROID_TOOLS_USE_BUNDLED_LIBUSB=OFF
CMAKE_CONFIGURE_ARGS+= -DANDROID_TOOLS_ADB_ENABLE_MDNS=OFF
BORINGSSL_SRC= ${TOOLBASE}/share/boringssl-source
# The source-only provider lives outside WRKSRC. Allow its own private
# headers through cwrappers without exposing any host libraries.
BUILDLINK_PASSTHRU_DIRS+= ${BORINGSSL_SRC}
# Keep producer source paths out of __FILE__ strings in staged Android Tools.
CWRAPPERS_APPEND.cc+=	-fmacro-prefix-map=${BORINGSSL_SRC}=boringssl
CWRAPPERS_APPEND.cxx+=	-fmacro-prefix-map=${BORINGSSL_SRC}=boringssl
CMAKE_CONFIGURE_ARGS+= -DANDROID_TOOLS_BORINGSSL_SOURCE_DIR:PATH=${BORINGSSL_SRC}

post-extract:
	${CP} ${FILESDIR}/usb_netbsd.cpp ${WRKSRC}/vendor/core/fastboot/

.include "../../mk/bsd.prefs.mk"
.include "../../devel/cmake/build.mk"
.include "../../devel/protobuf/buildlink3.mk"
.include "../../devel/protobuf/host-protoc.mk"
# libziparchive exposes a FRIEND_TEST declaration even in production.
BUILDLINK_DEPMETHOD.googletest=	build
.include "../../devel/googletest/buildlink3.mk"
.include "../../devel/libusb1/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../archivers/brotli/buildlink3.mk"
.include "../../archivers/lz4/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../devel/pcre2/buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
