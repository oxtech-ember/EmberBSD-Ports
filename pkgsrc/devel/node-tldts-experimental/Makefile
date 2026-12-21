# Origin: EmberBSD contributors (AI-assisted); shared upstream JavaScript module.
DISTNAME= tldts-experimental-7.6.10
PKGNAME= node-tldts-experimental-7.6.10
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/tldts-experimental/-/
EXTRACT_SUFX= .tgz
DIST_SUBDIR= node-tldts-experimental
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://github.com/remusao/tldts#readme
COMMENT= Shared tldts-experimental JavaScript module
LICENSE= mit
JS_MODULE_NAME= tldts-experimental
JS_MODULE_DEPENDS+= tldts-core=node-tldts-core>=7.6.10<8:../../devel/node-tldts-core

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
