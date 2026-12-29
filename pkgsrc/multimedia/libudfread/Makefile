# $NetBSD$

DISTNAME=	libudfread-1.2.0
CATEGORIES=	multimedia
MASTER_SITES=	https://download.videolan.org/pub/videolan/libudfread/
EXTRACT_SUFX=	.tar.xz

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://code.videolan.org/videolan/libudfread
COMMENT=	Library for reading Universal Disk Format filesystems
LICENSE=	gnu-lgpl-v2.1

MESON_ARGS+=	-Ddefault_library=shared

.include "../../devel/meson/build.mk"
.include "../../mk/bsd.pkg.mk"
