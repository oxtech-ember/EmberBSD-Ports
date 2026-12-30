# $NetBSD: Makefile,v 1.2 2026/09/02 19:03:40 wiz Exp $

PKGNAME=	${DISTNAME:S/ffmpeg/ffplay9/}
PKGREVISION=	2
MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://ffmpeg.org/
COMMENT=	Simple SDL frontend for FFmpeg

USE_LANGUAGES=		c
USE_CC_FEATURES=	c11

CONFIGURE_ARGS+=	--arch=${MACHINE_ARCH}
CONFIGURE_ARGS+=	--disable-static
CONFIGURE_ARGS+=	--enable-sdl3
CONFIGURE_ARGS+=	--disable-ffmpeg
CONFIGURE_ARGS+=	--disable-ffprobe
CONFIGURE_ARGS+=	--disable-encoders
CONFIGURE_ARGS+=	--disable-decoders
CONFIGURE_ARGS+=	--disable-hwaccels
CONFIGURE_ARGS+=	--disable-muxers
CONFIGURE_ARGS+=	--disable-demuxers
CONFIGURE_ARGS+=	--disable-parsers
CONFIGURE_ARGS+=	--disable-bsfs
CONFIGURE_ARGS+=	--disable-protocols
CONFIGURE_ARGS+=	--disable-devices
CONFIGURE_ARGS+=	--disable-filters
CONFIGURE_ARGS+=	--disable-htmlpages
CONFIGURE_ARGS+=	--disable-podpages
CONFIGURE_ARGS+=	--disable-txtpages
CONFIGURE_ARGS+=	--enable-ffplay

# Link to the common FFmpeg build without rebuilding its libraries.
BUILD_TARGET=		ffplay9 doc/ffplay9.1
MAKE_FLAGS+=		FF_DEP_LIBS= FF_STATIC_DEP_LIBS=
LDFLAGS+=		-L${BUILDLINK_DIR}/lib/ffmpeg9

post-patch:
	${PATCH} -d ${WRKSRC} -p0 -F 0 < ${.CURDIR}/files/ffplay-sdl3.patch

INSTALLATION_DIRS+=	bin ${PKGMANDIR}/man1

do-install:
	${INSTALL_PROGRAM} ${WRKSRC}/ffplay9 ${DESTDIR}${PREFIX}/bin
	${INSTALL_MAN} ${WRKSRC}/doc/ffplay9.1 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man1

.include "../../devel/SDL3/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../multimedia/ffmpeg9/Makefile.common"
.include "../../mk/bsd.pkg.mk"
