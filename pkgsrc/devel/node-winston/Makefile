# Origin: EmberBSD (AI-assisted).
DISTNAME= winston-3.19.0
PKGNAME= node-winston-3.19.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/winston/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/winston
COMMENT= Common winston JavaScript module
LICENSE= mit
JS_MODULE_NAME= winston
JS_MODULE_DEPENDS+= @colors/colors=node-colors-colors>=1.6.1:../../devel/node-colors-colors
JS_MODULE_DEPENDS+= @dabh/diagnostics=node-dabh-diagnostics>=2.0.9:../../devel/node-dabh-diagnostics
JS_MODULE_DEPENDS+= async=node-async>=3.2.6:../../devel/node-async
JS_MODULE_DEPENDS+= is-stream=node-is-stream>=4.0.1:../../devel/node-is-stream
JS_MODULE_DEPENDS+= logform=node-logform>=2.7.0:../../devel/node-logform
JS_MODULE_DEPENDS+= one-time=node-one-time>=1.0.0:../../devel/node-one-time
JS_MODULE_DEPENDS+= readable-stream=node-readable-stream>=4.8.0:../../devel/node-readable-stream
JS_MODULE_DEPENDS+= safe-stable-stringify=node-safe-stable-stringify>=3.0.1:../../devel/node-safe-stable-stringify
JS_MODULE_DEPENDS+= stack-trace=node-stack-trace>=1.0.0:../../devel/node-stack-trace
JS_MODULE_DEPENDS+= triple-beam=node-triple-beam>=1.4.1:../../devel/node-triple-beam
JS_MODULE_DEPENDS+= winston-transport=node-winston-transport>=4.9.0:../../devel/node-winston-transport
JS_MODULE_PATCH_BACKUPS+= package.json.orig
JS_MODULE_PATCH_BACKUPS+= lib/winston/logger.js.orig
JS_MODULE_PATCH_BACKUPS+= lib/winston/transports/stream.js.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
