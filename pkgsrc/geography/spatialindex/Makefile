# $NetBSD: Makefile,v 1.6 2026/09/06 17:53:14 gdt Exp $

DISTNAME=	spatialindex-2.1.0
CATEGORIES=	geography
MASTER_SITES=	-https://codeload.github.com/libspatialindex/libspatialindex/tar.gz/refs/tags/${PKGVERSION_NOREV}
WRKSRC=		${WRKDIR}/libspatialindex-${PKGVERSION_NOREV}
EXTRACT_SUFX=	.tar.gz

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://libspatialindex.github.io/
COMMENT=	Robust spatial indexing methods
LICENSE=	mit

USE_LANGUAGES=		c c++
USE_CXX_FEATURES+=	c++11

# Remediate upstream spelling /bin/sh as /bin/bash.
# https://github.com/libspatialindex/libspatialindex/issues/299
SUBST_CLASSES+=		bash
SUBST_STAGE.bash=	pre-test
SUBST_FILES.bash=	test/*.sh test/*/*/run
SUBST_SED.bash=		-e 's,/bin/bash,/bin/sh,g'

# Testing is not documented and googletest is not described.
# So far, testing does not seem useful, so left off.
# https://github.com/libspatialindex/libspatialindex/issues/298
# https://github.com/libspatialindex/libspatialindex/issues/300
#TEST_TARGET=	test
#TEST_DEPENDS+=		googletest-[0-9]*:../../devel/googletest
#.include "../../devel/googletest/buildlink3.mk"
#USE_CXX_FEATURES+=	c++17

TOOL_DEPENDS+=	cmake>=3.13:../../devel/cmake

.include "../../devel/cmake/build.mk"

CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING:BOOL=OFF

.include "../../mk/bsd.pkg.mk"
