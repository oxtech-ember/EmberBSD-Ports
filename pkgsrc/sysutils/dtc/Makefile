# $NetBSD: Makefile,v 1.14 2026/06/09 07:57:07 adam Exp $

.include "../../sysutils/dtc/Makefile.common"

DISTNAME=	dtc-${DTC_VERSION}
CATEGORIES=	sysutils devel
MASTER_SITES=	https://www.kernel.org/pub/software/utils/dtc/
EXTRACT_SUFX=	.tar.xz

MAINTAINER=	joe.davis512@gmail.com
HOMEPAGE=	https://www.devicetree.org/
COMMENT=	Device Tree Compiler (dtc)
LICENSE=	gnu-gpl-v2

USE_TOOLS+=	bash:run bison flex gmake awk

# Keep upstream -Werror effective through pkgsrc compiler wrappers.
CFLAGS+=	-Werror=implicit-int -Werror=int-conversion
CFLAGS+=	-Werror=incompatible-pointer-types

REPLACE_BASH+=	dtdiff

MAKE_FLAGS+=	PREFIX=${PREFIX}
MAKE_FLAGS+=	DESTDIR=${DESTDIR}
MAKE_FLAGS+=	INSTALL=${INSTALL:Q}
MAKE_FLAGS+=	NO_PYTHON=1
# The library format follows the selected target OS, not the build host.
MAKE_FLAGS+=	HOSTOS=${LOWER_OPSYS}
MAKE_FLAGS+=	TEST_SHELL=${SH:Q}

TEST_TARGET=	check

BUILDLINK_TRANSFORM.SunOS+=	rm:-Wl,--version-script=libfdt/version.lds

# Reissue the netbsd-11 amd64 package without the 11.99.11 label.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	1 # base: EmberBSD 11.2
.endif

.include "../../mk/bsd.pkg.mk"
