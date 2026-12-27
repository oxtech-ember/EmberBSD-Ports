# SPDX-License-Identifier: MIT
# Origin: EmberBSD (AI-assisted), based on the upstream Spectra release.
DISTNAME=	spectra-1.2.0
CATEGORIES=	math
MASTER_SITES=	${MASTER_SITE_GITHUB:=yixuan/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://spectralib.org/
COMMENT=	C++ library for large scale eigenvalue problems
LICENSE=	mpl-2.0

USE_LANGUAGES=	c++
USE_CXX_FEATURES=	c++17
WRKSRC=		${WRKDIR}/${DISTNAME}

INSTALLATION_DIRS+=	share/licenses/${PKGBASE}
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}

.include "../../devel/cmake/build.mk"
BUILDLINK_DEPMETHOD.eigen3=	full
.include "../../math/eigen3/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
