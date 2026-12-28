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
JS_MODULE_DEPENDS+= @babel/runtime=node-babel-runtime>=8.1.8:../../devel/node-babel-runtime
JS_MODULE_DEPENDS+= fast-unique-numbers=node-fast-unique-numbers>=10.0.2:../../devel/node-fast-unique-numbers
JS_MODULE_DEPENDS+= tslib=node-tslib>=2.9.1:../../devel/node-tslib
JS_MODULE_PATCH_BACKUPS+= package.json.orig
JS_MODULE_PATCH_BACKUPS+= build/es2019/helpers/create-message-handler.js.orig
JS_MODULE_PATCH_BACKUPS+= build/es2019/helpers/extend-worker-implementation.js.orig
JS_MODULE_PATCH_BACKUPS+= build/es2019/interfaces/index.js.orig
JS_MODULE_PATCH_BACKUPS+= build/es2019/module.js.orig
JS_MODULE_PATCH_BACKUPS+= build/es2019/types/index.js.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
