# Origin: EmberBSD (AI-assisted); upstream header-only dependency.
DISTNAME=	SafeInt-3.0.30
PKGNAME=	safeint-3.0.30
CATEGORIES=	devel
MASTER_SITES=	-https://github.com/dcleblanc/SafeInt/archive/refs/tags/3.0.30.zip
EXTRACT_SUFX=	.zip

WRKSRC=		${WRKDIR}/SafeInt-3.0.30
MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/dcleblanc/SafeInt
COMMENT=	Header-only checked integer arithmetic for C++
LICENSE=	mit

NO_ARCH=	yes
NO_BUILD=	yes
NO_CONFIGURE=	yes
USE_LANGUAGES=	# none
EXTRACT_USING=	bsdtar

INSTALLATION_DIRS+=	include share/licenses/safeint

do-install:
	${INSTALL_DATA} ${WRKSRC:Q}/SafeInt.hpp ${DESTDIR:Q}${PREFIX:Q}/include/SafeInt.hpp
	${INSTALL_DATA} ${WRKSRC:Q}/safe_math.h ${DESTDIR:Q}${PREFIX:Q}/include/safe_math.h
	${INSTALL_DATA} ${WRKSRC:Q}/safe_math_impl.h ${DESTDIR:Q}${PREFIX:Q}/include/safe_math_impl.h
	${INSTALL_DATA} ${WRKSRC:Q}/LICENSE ${DESTDIR:Q}${PREFIX:Q}/share/licenses/safeint/LICENSE

.include "../../mk/bsd.pkg.mk"
