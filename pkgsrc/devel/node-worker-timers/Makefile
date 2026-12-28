# Origin: EmberBSD (AI-assisted).
DISTNAME= worker-timers-8.0.36
PKGNAME= node-worker-timers-8.0.36
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/worker-timers/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/worker-timers
COMMENT= Common worker-timers JavaScript module
LICENSE= mit
JS_MODULE_NAME= worker-timers
JS_MODULE_DEPENDS+= @babel/runtime=node-babel-runtime>=7.29.7:../../devel/node-babel-runtime
JS_MODULE_DEPENDS+= tslib=node-tslib>=2.9.1:../../devel/node-tslib
JS_MODULE_DEPENDS+= worker-timers-broker=node-worker-timers-broker>=8.0.19:../../devel/node-worker-timers-broker
JS_MODULE_DEPENDS+= worker-timers-worker=node-worker-timers-worker>=9.0.16:../../devel/node-worker-timers-worker

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
