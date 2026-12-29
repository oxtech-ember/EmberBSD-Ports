DISTNAME=		fstrcmp-0.7.D001
PKGNAME=		libfstrcmp-0.7.D001
CATEGORIES=		devel
MASTER_SITES=		https://mirrors.kodi.tv/build-deps/sources/

MAINTAINER=		pkgsrc-users@NetBSD.org
HOMEPAGE=		https://fstrcmp.sourceforge.net/
COMMENT=		Fuzzy string comparison library
LICENSE=		gnu-gpl-v3

GNU_CONFIGURE=		yes
USE_LIBTOOL=		yes
USE_TOOLS+=		gmake pkg-config
USE_LANGUAGES=		c
BUILD_TARGET=		lib/libfstrcmp.la
INSTALL_TARGET=		install-include install-libdir

.include "../../mk/bsd.pkg.mk"
