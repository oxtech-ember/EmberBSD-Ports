# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	libsais-2.12.3
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=IlyaGrebnov/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/IlyaGrebnov/libsais/
COMMENT=	Suffix array and Burrows-Wheeler transform library
LICENSE=	apache-2.0

USE_LANGUAGES=	c

CMAKE_CONFIGURE_ARGS+=	-DLIBSAIS_BUILD_SHARED_LIB=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release

.include "../../devel/cmake/build.mk"

.include "../../mk/bsd.pkg.mk"
