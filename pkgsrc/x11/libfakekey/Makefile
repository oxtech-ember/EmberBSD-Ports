# $NetBSD: Makefile,v 1.6 2026/01/04 15:34:52 wiz Exp $

DISTNAME=	libfakekey-0.3
CATEGORIES=	x11
# The Debian source archive matches the Yocto Project 0.3 tag (7ad8859).
MASTER_SITES=	https://deb.debian.org/debian/pool/main/libf/libfakekey/
EXTRACT_SUFX=	.tar.xz
DISTFILES=	${DISTNAME:S/-/_/}+git20170516.orig${EXTRACT_SUFX}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://git.yoctoproject.org/libfakekey/
COMMENT=	X Virtual Keyboard Library
LICENSE=	gnu-lgpl-v2

WRKSRC=		${WRKDIR}/libfakekey
GNU_CONFIGURE=	yes
USE_LIBTOOL=	yes
USE_TOOLS+=	autoconf automake autoreconf pkg-config

PKGCONFIG_OVERRIDE+=	libfakekey.pc.in

pre-configure:
	cd ${WRKSRC:Q} && autoreconf -fi

.include "../../x11/libXtst/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
