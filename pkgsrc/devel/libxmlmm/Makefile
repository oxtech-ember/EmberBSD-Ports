# Origin: EmberBSD (AI-assisted), pinned by dbcppp v3.2.6.
DISTNAME=	libxmlmm-7785640790789da74cb3385d7d3e0d002460bc5a
PKGNAME=	libxmlmm-1.0.0
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=xR3b0rn/}
GITHUB_PROJECT=	libxmlmm
GITHUB_TAG=	7785640790789da74cb3385d7d3e0d002460bc5a

HOMEPAGE=	https://github.com/xR3b0rn/libxmlmm
COMMENT=	C++ wrapper for libxml2
LICENSE=	mit
LICENSE_FILE=	${WRKSRC}/README.md

USE_LANGUAGES=	c c++
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib

INSTALLATION_DIRS+=	share/licenses/${PKGBASE}
post-install:
	${INSTALL_DATA} ${WRKSRC}/README.md ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/README.md

.include "../../textproc/libxml2/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
