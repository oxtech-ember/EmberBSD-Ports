# Origin: EmberBSD (AI-assisted).
DISTNAME= stream-13.0.0
PKGNAME= node-serialport-stream-13.0.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/@serialport/stream/-/
DIST_SUBDIR= nodejs/node-serialport-stream
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/@serialport/stream
COMMENT= Common @serialport/stream JavaScript module
LICENSE= mit
JS_MODULE_NAME= @serialport/stream
JS_MODULE_DEPENDS+= @serialport/bindings-interface=node-serialport-bindings-interface>=1.2.2:../../devel/node-serialport-bindings-interface
JS_MODULE_DEPENDS+= debug=node-debug>=4.4.3:../../devel/node-debug
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
