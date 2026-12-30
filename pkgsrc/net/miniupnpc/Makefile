# $NetBSD: Makefile,v 1.10 2025/05/17 19:16:59 zafer Exp $

DISTNAME=	miniupnpc-2.3.5
CATEGORIES=	net
MASTER_SITES=	https://miniupnp.tuxfamily.org/files/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://miniupnp.tuxfamily.org/
COMMENT=	Client and library for UPnP IGD services
LICENSE=	modified-bsd

USE_TOOLS+=	gmake
USE_LANGUAGES=	c99

MAKE_FLAGS+=	INSTALLDIRMAN=${PREFIX}/${PKGMANDIR}

CPPFLAGS.SunOS+=	-D__EXTENSIONS__
LDFLAGS.SunOS+=		-lsocket -lnsl

.include "../../mk/bsd.pkg.mk"
