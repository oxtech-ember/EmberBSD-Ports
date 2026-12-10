# $NetBSD: Makefile,v 1.30 2024/07/15 10:26:47 adam Exp $

DISTNAME=	libupnp-22.4.0
CATEGORIES=	net
MASTER_SITES=	https://github.com/pupnp/pupnp/releases/download/release-${PKGVERSION_NOREV}/
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://pupnp.github.io/pupnp/
COMMENT=	Portable Universal Plug and Play (UPnP) SDK
LICENSE=	modified-bsd

USE_LANGUAGES=	c
USE_TOOLS+=	pkg-config
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DUPNP_BUILD_SAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DUPNP_ENABLE_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DUPNP_ENABLE_TESTING_INTEGRATION=OFF
# Gerbera uses nonblocking TCP and restarts its miniserver on the same port.
CMAKE_CONFIGURE_ARGS+=	-DUPNP_ENABLE_BLOCKING_TCP_CONNECTIONS=OFF
CMAKE_CONFIGURE_ARGS+=	-DUPNP_MINISERVER_REUSEADDR=ON

CFLAGS.SunOS+=	-D_POSIX_PTHREAD_SEMANTICS

post-install:
	${INSTALL_DATA} ${WRKSRC}/upnp/inc/upnpdebug.h \
	    ${DESTDIR}${PREFIX}/include/upnp

.include "../../mk/bsd.prefs.mk"
PLIST_SRC=	${.CURDIR}/PLIST
.if ${OPSYS} == "Darwin"
PLIST_SRC+=	${.CURDIR}/PLIST.Darwin
.else
PLIST_SRC+=	${.CURDIR}/PLIST.unix
.endif

.include "options.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
