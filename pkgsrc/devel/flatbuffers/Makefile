# $NetBSD: Makefile,v 1.9 2026/02/28 02:08:52 ryoon Exp $

DISTNAME=	flatbuffers-26.12.11
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=google/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	minskim@NetBSD.org
HOMEPAGE=	https://flatbuffers.dev/
COMMENT=	Memory efficient serialization library
LICENSE=	apache-2.0

USE_CMAKE=	yes
USE_LANGUAGES=	c c++

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DFLATBUFFERS_BUILD_SHAREDLIB=ON
# Tests and samples are selected separately; target flatc cannot run on the host.
CMAKE_CONFIGURE_ARGS+=	-DFLATBUFFERS_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5

USE_CXX_FEATURES+=	c++11

BUILDLINK_TRANSFORM+=	rm:-Werror

.include "../../mk/bsd.pkg.mk"
