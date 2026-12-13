# $NetBSD$

DISTNAME=	libphonenumber-9.0.44
CATEGORIES=	comms
MASTER_SITES=	${MASTER_SITE_GITHUB:=google/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/google/libphonenumber
COMMENT=	Google phone number parsing and formatting library
LICENSE=	apache-2.0

WRKSRC=		${WRKDIR}/${DISTNAME}/cpp

.include "../../devel/cmake/build.mk"

USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++17
# Logging macros in protobuf and Abseil expand __FILE__ in the build tree.
CXXFLAGS+=	-fmacro-prefix-map=${WRKDIR}=.
USE_TOOLS+=	pkg-config

# Use the metadata shipped in the source tree. The host protoc generates
# the C++ protobuf sources. The geocoder and tests are not built.
CMAKE_CONFIGURE_ARGS+=	-DBUILD_GEOCODER:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_STATIC_LIB:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DREGENERATE_METADATA:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_BOOST:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_STDMUTEX:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DUSE_RE2:BOOL=OFF
# Generate C++ sources with the Protobuf version used by the target SDK.
.include "../../devel/protobuf/host-protoc.mk"
CMAKE_CONFIGURE_ARGS+=	-DPROTOC_BIN:FILEPATH=${PROTOC_FOR_BUILD:Q}

.include "../../devel/abseil/buildlink3.mk"
.include "../../devel/protobuf/buildlink3.mk"
.include "../../textproc/icu/buildlink3.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
PKGREVISION=	1	# Link to libprotobuf.so.37.0.0.
.endif

.include "../../mk/bsd.pkg.mk"
