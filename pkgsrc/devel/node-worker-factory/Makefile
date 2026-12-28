# Origin: EmberBSD (AI-assisted).
DISTNAME= worker-factory-7.0.51
PKGNAME= node-worker-factory-7.0.51
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/worker-factory/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/worker-factory
COMMENT= Common worker-factory JavaScript module
LICENSE= mit
JS_MODULE_NAME= worker-factory
JS_MODULE_DEPENDS+= @babel/runtime=node-babel-runtime>=7.29.7:../../devel/node-babel-runtime
JS_MODULE_DEPENDS+= fast-unique-numbers=node-fast-unique-numbers>=9.0.27:../../devel/node-fast-unique-numbers
JS_MODULE_DEPENDS+= tslib=node-tslib>=2.9.1:../../devel/node-tslib

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
