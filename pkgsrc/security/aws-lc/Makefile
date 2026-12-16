# $NetBSD$
# Origin: AWS-LC contributors. EmberBSD packaging (AI-assisted).

DISTNAME=	aws-lc-5.18.0
CATEGORIES=	security
MASTER_SITES=	${MASTER_SITE_GITHUB:=aws/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/aws/aws-lc/
COMMENT=	Shared AWS Libcrypto libraries and Rust bindings
LICENSE=	apache-2.0 AND isc AND mit AND modified-bsd

USE_LANGUAGES=	c c++
USE_TOOLS+=	perl
TOOL_DEPENDS+=	rust-bindgen>=0.73.2:../../devel/rust-bindgen

# Install versioned libraries alongside OpenSSL. Keep its headers and tools intact.
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DIST_PKG=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DBUILD_LIBSSL=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DDISABLE_GO=ON
CMAKE_CONFIGURE_ARGS+=	-DGENERATE_RUST_BINDINGS=ON
CMAKE_CONFIGURE_ARGS+=	-DBINDGEN_EXECUTABLE=${TOOLBASE}/bin/bindgen

.include "../../mk/bsd.prefs.mk"

# The host bindgen parses the target headers during the build.
MAKE_ENV+=		LIBCLANG_PATH=${TOOLBASE:Q}/lib
MAKE_ENV+=		CLANG_PATH=${TOOLBASE:Q}/bin/clang
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
_AWSLC_CLANG_ARGS=	--target=${MACHINE_GNU_PLATFORM} --sysroot=${CROSS_DESTDIR}
MAKE_ENV+=		BINDGEN_EXTRA_CLANG_ARGS=${_AWSLC_CLANG_ARGS:Q}
.endif

INSTALLATION_DIRS+=	share/licenses/aws-lc

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/aws-lc/

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
