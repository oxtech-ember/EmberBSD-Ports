# Origin: EmberBSD (AI-assisted); shared schemas and headers for LiteRT.
ML_DRIFT_REV=	0e42f8e411484e337a7e1c5c6ca7761ed047d543
DISTNAME=	ml-drift-${ML_DRIFT_REV}
PKGNAME=	ml-drift-source-0.0.20261223
CATEGORIES=	devel
MASTER_SITES=	-https://github.com/google-ai-edge/ml-drift/archive/${ML_DRIFT_REV}.tar.gz

WRKSRC=		${WRKDIR}/ml-drift-${ML_DRIFT_REV}
MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/google-ai-edge/ml-drift
COMMENT=	ML Drift headers and schemas used by LiteRT builds
LICENSE=	apache-2.0

NO_ARCH=	yes
NO_BUILD=	yes
NO_CONFIGURE=	yes
USE_LANGUAGES=	# source only
USE_TOOLS+=	find sort pax
CHECK_INTERPRETER_SKIP+=	share/ml-drift-source/*

INSTALLATION_DIRS=	share/ml-drift-source share/licenses/ml-drift

do-install:
	cd ${WRKSRC:Q} && ${FIND} ml_drift -type f \( -name '*.h' -o -name '*.fbs' \) \
	    -print | ${PAX} -rw -pp ${DESTDIR:Q}${PREFIX:Q}/share/ml-drift-source
	${INSTALL_DATA} ${WRKSRC:Q}/LICENSE ${DESTDIR:Q}${PREFIX:Q}/share/licenses/ml-drift/LICENSE

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} share/ml-drift-source share/licenses/ml-drift -type f -print | ${SORT};

.include "../../mk/bsd.pkg.mk"
