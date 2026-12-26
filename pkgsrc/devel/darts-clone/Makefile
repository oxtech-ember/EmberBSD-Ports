# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	darts-clone-0.32h
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=s-yata/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/s-yata/darts-clone/
COMMENT=	Compact double-array trie for C++
LICENSE=	2-clause-bsd

NO_BUILD=	yes
USE_LANGUAGES=	# none

INSTALLATION_DIRS=	include/darts-clone

do-install:
	${INSTALL_DATA} ${WRKSRC}/include/darts.h ${DESTDIR}${PREFIX}/include/darts-clone/

.include "../../mk/bsd.pkg.mk"
