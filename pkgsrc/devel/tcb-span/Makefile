# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	tcb-span-20220615
PKGREVISION=	2
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=tcbrindle/}
GITHUB_PROJECT=	span
GITHUB_TAG=	836dc6a0efd9849cb194e88e4aa2387436bb079b
WRKSRC=		${WRKDIR}/span-${GITHUB_TAG}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/tcbrindle/span
COMMENT=	Single-header C++ span library with ROS CMake provider
LICENSE=	boost-license
PATCHDIR=	${.CURDIR}/patches

NO_BUILD=	yes
NO_ARCH=	yes
USE_LANGUAGES=	# none
INSTALLATION_DIRS=	include/tcb include/tcb_span share/tcb_span/cmake share/licenses/${PKGBASE}

do-install:
	${INSTALL_DATA} ${WRKSRC}/include/tcb/span.hpp ${DESTDIR}${PREFIX}/include/tcb/span.hpp
	${INSTALL_DATA} ${FILESDIR}/span.hpp ${DESTDIR}${PREFIX}/include/tcb_span/span.hpp
	${INSTALL_DATA} ${FILESDIR}/tcb_spanConfig.cmake ${DESTDIR}${PREFIX}/share/tcb_span/cmake/tcb_spanConfig.cmake
	${INSTALL_DATA} ${WRKSRC}/LICENSE_1_0.txt ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE_1_0.txt

.include "../../mk/bsd.pkg.mk"
