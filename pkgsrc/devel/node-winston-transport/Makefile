# Origin: EmberBSD (AI-assisted).
DISTNAME= winston-transport-4.9.0
PKGNAME= node-winston-transport-4.9.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/winston-transport/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/winston-transport
COMMENT= Common winston-transport JavaScript module
LICENSE= mit
JS_MODULE_NAME= winston-transport
JS_MODULE_DEPENDS+= logform=node-logform>=2.7.0:../../devel/node-logform
JS_MODULE_DEPENDS+= readable-stream=node-readable-stream>=4.8.0:../../devel/node-readable-stream
JS_MODULE_DEPENDS+= triple-beam=node-triple-beam>=1.4.1:../../devel/node-triple-beam
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
