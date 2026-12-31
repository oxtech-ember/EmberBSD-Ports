# $NetBSD$
# Origin: EmberBSD (AI-assisted). Sigil's editing API differs from gumbo-parser.

DISTNAME=	sigil-gumbo-20250120
PKGREVISION=	1
CATEGORIES=	www
MASTER_SITES=	${MASTER_SITE_GITHUB:=Sigil-Ebook/}
GITHUB_PROJECT=	sigil-gumbo
GITHUB_TAG=	df7db0f08796092eaec37b0222d3f5c80e5de474

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/Sigil-Ebook/sigil-gumbo/
COMMENT=	HTML5 parser with Sigil's XHTML editing extensions
LICENSE=	apache-2.0

USE_LANGUAGES=	c

# Upstream's subtree build produces no installed library or headers.
post-extract:
	${CP} ${FILESDIR}/CMakeLists.txt ${WRKSRC}/CMakeLists.txt

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
