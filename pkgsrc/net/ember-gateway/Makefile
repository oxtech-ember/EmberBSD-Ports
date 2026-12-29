# EmberBSD console gateway examples.
DISTNAME=	EmberBSD-Examples
PKGNAME=	ember-gateway-0.1.0
CATEGORIES=	net
MASTER_SITES=	${MASTER_SITE_GITHUB:=oxtech-ember/}
GITHUB_PROJECT=	EmberBSD-Examples
GITHUB_TAG=	acc1eecf9c4a69745fc6c4584ed9d8849ea3377c
WRKSRC=		${WRKDIR}/${GITHUB_PROJECT}-${GITHUB_TAG}/network/gateway

HOMEPAGE=	https://github.com/oxtech-ember/EmberBSD-Examples/tree/${GITHUB_TAG}/network/gateway
COMMENT=	Generate isolated NPF, DHCP and DNS examples for a wired IPv4 gateway
LICENSE=	mit

USE_LANGUAGES=	# none
NO_BUILD=	yes
INSTALLATION_DIRS=	share/examples/ember-gateway

do-install:
	${INSTALL_SCRIPT} ${WRKSRC}/prepare.sh ${DESTDIR}${PREFIX}/share/examples/ember-gateway
	${INSTALL_DATA} ${WRKSRC}/README.md ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/examples/ember-gateway

.include "../../mk/bsd.pkg.mk"
