# $NetBSD: Makefile,v 1.10 2025/11/29 07:15:35 wiz Exp $

DISTNAME=	codec2-2.0.0
CATEGORIES=	ham
MASTER_SITES=	${MASTER_SITE_GITHUB:=drowe67/}
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	dbj@NetBSD.org
HOMEPAGE=	https://www.rowetel.com/?page_id=452
COMMENT=	Speech codec for between 700 and 3200 bit/s
LICENSE=	gnu-lgpl-v2.1

USE_CC_FEATURES=	c99
USE_LANGUAGES=	c

CMAKE_GENERATOR=	ninja
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DUNITTEST=OFF
CMAKE_CONFIGURE_ARGS+=	-DHF_DATA=OFF

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
CMAKE_CONFIGURE_ARGS+=	-DCODEC2_NATIVE_CODEBOOK:FILEPATH=${WRKDIR}/generate_codebook

pre-configure:
	${NATIVE_CC} ${NATIVE_CPPFLAGS} ${NATIVE_CFLAGS} ${WRKSRC}/src/generate_codebook.c \
	    ${NATIVE_LDFLAGS} -lm -o ${WRKDIR}/generate_codebook
.endif

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
