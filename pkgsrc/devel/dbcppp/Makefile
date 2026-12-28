# Origin: EmberBSD (AI-assisted), upstream stable release.
DISTNAME=	dbcppp-3.2.6
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=xR3b0rn/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/xR3b0rn/dbcppp
COMMENT=	C and C++ DBC parser and decoder
LICENSE=	mit

USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++17
CMAKE_CONFIGURE_ARGS+=	-Dbuild_tests=OFF
CMAKE_CONFIGURE_ARGS+=	-Dbuild_examples=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DLIBXMLMM_PREFIX=${BUILDLINK_PREFIX.libxmlmm}

post-extract:
	${RM} -rf ${WRKSRC}/third-party/boost

INSTALLATION_DIRS+=	share/licenses/${PKGBASE}
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE

.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/cxxopts/buildlink3.mk"
.include "../../devel/libxmlmm/buildlink3.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
