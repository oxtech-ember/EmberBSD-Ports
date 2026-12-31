# $NetBSD$
# Origin: EmberBSD (AI-assisted), based on NetBSD pkgsrc.

DISTNAME=	discount-3.0.2.0
CATEGORIES=	textproc
MASTER_SITES=	${MASTER_SITE_GITHUB:=Orc/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	schmonz@NetBSD.org
HOMEPAGE=	https://www.pell.portland.or.us/~orc/Code/discount/
COMMENT=	Markdown C implementation
LICENSE=	modified-bsd

CONFLICTS+=	multimarkdown-[0-9]*

CONFIGURE_DIR=	cmake
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DDISCOUNT_INSTALL_SAMPLES=ON
CMAKE_CONFIGURE_ARGS+=	-DDISCOUNT_CXX_BINDING=ON
CMAKE_CONFIGURE_ARGS+=	-DCC_FOR_BUILD=${NATIVE_CC:Q}

INSTALLATION_DIRS+=	${PKGMANDIR}/man1 ${PKGMANDIR}/man3 ${PKGMANDIR}/man7

post-install:
.for section in 1 3 7
	${INSTALL_MAN} ${WRKSRC}/*.${section} ${DESTDIR}${PREFIX}/${PKGMANDIR}/man${section}
.endfor

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
