# Origin: EmberBSD (AI-assisted).
DISTNAME= readable-stream-4.8.0
PKGNAME= node-readable-stream-4.8.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/readable-stream/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/readable-stream
COMMENT= Common readable-stream JavaScript module
LICENSE= mit
JS_MODULE_NAME= readable-stream
JS_MODULE_DEPENDS+= buffer=node-buffer>=6.0.3:../../devel/node-buffer
JS_MODULE_DEPENDS+= events=node-events>=3.3.0:../../devel/node-events
JS_MODULE_DEPENDS+= process=node-process>=0.11.10:../../devel/node-process
JS_MODULE_DEPENDS+= string_decoder=node-string_decoder>=1.4.0:../../devel/node-string_decoder
JS_MODULE_PATCH_BACKUPS+= package.json.orig
JS_MODULE_PATCH_BACKUPS+= lib/internal/streams/duplexify.js.orig
JS_MODULE_PATCH_BACKUPS+= lib/internal/streams/operators.js.orig
JS_MODULE_PATCH_BACKUPS+= lib/internal/streams/pipeline.js.orig
JS_MODULE_PATCH_BACKUPS+= lib/ours/util.js.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
