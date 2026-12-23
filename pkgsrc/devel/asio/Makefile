# $NetBSD: Makefile,v 1.9 2026/07/07 07:02:32 prlw1 Exp $

DISTNAME=	asio-1.40.0
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=chriskohlhoff/}
GITHUB_PROJECT=	asio
GITHUB_TAG=	asio-${PKGVERSION_NOREV:S/./-/g}
WRKSRC=		${WRKDIR}/asio-${GITHUB_TAG}

MAINTAINER=	prlw1@cam.ac.uk
HOMEPAGE=	https://think-async.com/Asio/
COMMENT=	Header-only C++ library for asynchronous programming
LICENSE=	boost-license

USE_LANGUAGES=	# none
USE_TOOLS=	pax
NO_CONFIGURE=	yes
NO_BUILD=	yes

INSTALLATION_DIRS=	include

post-patch:
	${RM} -f ${WRKSRC:Q}/include/asio/detail/impl/posix_event.ipp.orig

do-install:
	cd ${WRKSRC} && \
	${PAX} -r -w include/asio include/asio.hpp ${DESTDIR}${PREFIX}

.include "../../security/openssl/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
