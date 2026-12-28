# Origin: EmberBSD (AI-assisted).
DISTNAME= bonjour-service-1.4.4
PKGNAME= node-bonjour-service-1.4.4
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/bonjour-service/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/bonjour-service
COMMENT= Common bonjour-service JavaScript module
LICENSE= mit
JS_MODULE_NAME= bonjour-service
JS_MODULE_DEPENDS+= fast-deep-equal=node-fast-deep-equal>=3.1.5:../../devel/node-fast-deep-equal
JS_MODULE_DEPENDS+= multicast-dns=node-multicast-dns>=7.2.5:../../devel/node-multicast-dns

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
