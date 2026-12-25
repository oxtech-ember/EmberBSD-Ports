# EmberBSD static server variant of the shared Dropbear source.
FILESDIR=	${.CURDIR:H}/dropbear/files
PATCHDIR=	${.CURDIR:H}/dropbear/patches
DISTINFO_FILE=	${.CURDIR:H}/dropbear/distinfo
PLIST_SRC=	${.CURDIR:H}/dropbear/PLIST
DESCR_SRC=	${.CURDIR:H}/dropbear/DESCR

# Compression costs more CPU time on a small board than it saves.
DROPBEAR_NO_ZLIB=	yes
CONFIGURE_ARGS+=	--disable-zlib

.include "../../security/dropbear/Makefile.common"

PKGNAME=	${DISTNAME:S/^dropbear-/dropbear-appliance-/}
PKGREVISION=	1
CONFIGURE_ARGS+=	--enable-static
CPPFLAGS+=	-DROPBEAR_APPLIANCE_PROFILE
LDFLAGS.NetBSD+=	-Wl,--gc-sections -Wl,--no-eh-frame-hdr
LDFLAGS.NetBSD+=	-Wl,-T,${FILESDIR}/static-program.ld
CONFLICTS+=	dropbear-[0-9]*

.include "../../mk/bsd.pkg.mk"
