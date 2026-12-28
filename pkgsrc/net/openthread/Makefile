# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	openthread-2026.12.0
PKGREVISION=	1
CATEGORIES=	net
MASTER_SITES=	${MASTER_SITE_GITHUB:=openthread/}
GITHUB_PROJECT=	openthread
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/openthread/openthread/
COMMENT=	Common OpenThread sources for Thread stack consumers
LICENSE=	modified-bsd

PKGNAME=	openthread-source-${DISTNAME:S/openthread-//}
NO_BUILD=	yes
NO_CONFIGURE=	yes
NO_ARCH=	yes
USE_LANGUAGES=	# none
USE_TOOLS+=	find sort
INSTALLATION_DIRS=	share/openthread-source/tests

# Consumers select the radio and platform options at configure time.
# These scripts are source inputs and do not run from the package prefix.
CHECK_INTERPRETER_SKIP+=	share/openthread-source/*
post-patch:
	${FIND} ${WRKSRC:Q} -name '*.orig' -type f -exec ${RM} -f {} +

do-install:
	cd ${WRKSRC:Q} && ${CP} -R .default-version CMakeLists.txt LICENSE NOTICE etc examples \
	    include src third_party tools ${DESTDIR:Q}${PREFIX:Q}/share/openthread-source/
	${INSTALL_DATA} ${WRKSRC:Q}/tests/CMakeLists.txt ${DESTDIR:Q}${PREFIX:Q}/share/openthread-source/tests/

GENERATE_PLIST=	cd ${DESTDIR:Q}${PREFIX:Q} && \
	${FIND} share/openthread-source -type f -print | ${SORT};

.include "../../mk/bsd.pkg.mk"
