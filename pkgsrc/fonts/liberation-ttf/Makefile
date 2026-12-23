# $NetBSD: Makefile,v 1.21 2023/08/14 05:24:24 wiz Exp $

DISTNAME=	liberation-fonts-ttf-2.1.5
PKGNAME=	${DISTNAME:S/-fonts//}
PKGREVISION=	2
CATEGORIES=	fonts
MASTER_SITES=	https://github.com/liberationfonts/liberation-fonts/files/7261482/
DIST_SUBDIR=	liberation-ttf-${PKGVERSION_NOREV}-prebuilt

MAINTAINER=	bartosz.kuzma@gmail.com
HOMEPAGE=	https://github.com/liberationfonts/liberation-fonts
COMMENT=	TrueType fonts from Red Hat
LICENSE=	ofl-v1.1

USE_LANGUAGES=	# none
NO_BUILD=	yes
NO_CONFIGURE=	yes

DOCSDIR=	${PREFIX}/share/doc/${PKGBASE}
INSTALLATION_DIRS+=	${DOCSDIR}

do-install:
.for docfile in AUTHORS LICENSE README.md TODO ChangeLog
	${INSTALL_DATA} ${WRKSRC}/${docfile} ${DESTDIR}${DOCSDIR}
.endfor

.include "../../mk/fonts.mk"
.include "../../mk/bsd.pkg.mk"
