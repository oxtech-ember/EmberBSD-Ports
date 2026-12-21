# $NetBSD: Makefile,v 1.10 2025/05/06 12:12:04 wiz Exp $

DISTNAME=	cpp-httplib-0.72.0
CATEGORIES=	www
MASTER_SITES=	${MASTER_SITE_GITHUB:=yhirose/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/yhirose/cpp-httplib/
COMMENT=	C++ header-only HTTP/HTTPS server and client library
LICENSE=	mit

# Origin: NetBSD pkgsrc. EmberBSD uses the header-only interface.
# Keep optional transport and compression choices in each consumer.
USE_LANGUAGES=		c++
MESON_ARGS+=		-Dauto_features=disabled -Dcompile=false
INSTALLATION_DIRS+=	share/licenses/${PKGBASE}

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE

.include "../../devel/meson/build.mk"
.include "../../mk/bsd.pkg.mk"
