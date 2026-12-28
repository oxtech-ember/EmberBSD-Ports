# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	libmodbus-3.2.0
CATEGORIES=	comms
MASTER_SITES=	${MASTER_SITE_GITHUB:=stephane/}
GITHUB_PROJECT=	libmodbus
GITHUB_RELEASE=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://libmodbus.org/
COMMENT=	Portable Modbus RTU and TCP library
LICENSE=	gnu-lgpl-v2.1

GNU_CONFIGURE=	yes
USE_LIBTOOL=	yes
USE_TOOLS+=	pkg-config

CONFIGURE_ARGS+=	--disable-static --disable-tests
PKGCONFIG_OVERRIDE+=	libmodbus.pc.in

.include "../../mk/bsd.pkg.mk"
