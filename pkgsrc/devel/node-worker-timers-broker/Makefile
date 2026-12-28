# Origin: EmberBSD (AI-assisted).
DISTNAME= worker-timers-broker-8.0.19
PKGNAME= node-worker-timers-broker-8.0.19
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/worker-timers-broker/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/worker-timers-broker
COMMENT= Common worker-timers-broker JavaScript module
LICENSE= mit
JS_MODULE_NAME= worker-timers-broker
JS_MODULE_DEPENDS+= @babel/runtime=node-babel-runtime>=8.1.8:../../devel/node-babel-runtime
JS_MODULE_DEPENDS+= broker-factory=node-broker-factory>=3.1.16:../../devel/node-broker-factory
JS_MODULE_DEPENDS+= fast-unique-numbers=node-fast-unique-numbers>=10.0.2:../../devel/node-fast-unique-numbers
JS_MODULE_DEPENDS+= tslib=node-tslib>=2.9.1:../../devel/node-tslib
JS_MODULE_DEPENDS+= worker-timers-worker=node-worker-timers-worker>=9.0.16:../../devel/node-worker-timers-worker
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
