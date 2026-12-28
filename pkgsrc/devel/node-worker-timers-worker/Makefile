# Origin: EmberBSD (AI-assisted).
DISTNAME= worker-timers-worker-9.0.16
PKGNAME= node-worker-timers-worker-9.0.16
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/worker-timers-worker/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/worker-timers-worker
COMMENT= Common worker-timers-worker JavaScript module
LICENSE= mit
JS_MODULE_NAME= worker-timers-worker
JS_MODULE_DEPENDS+= @babel/runtime=node-babel-runtime>=7.29.7:../../devel/node-babel-runtime
JS_MODULE_DEPENDS+= tslib=node-tslib>=2.9.1:../../devel/node-tslib
JS_MODULE_DEPENDS+= worker-factory=node-worker-factory>=7.0.51:../../devel/node-worker-factory

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
