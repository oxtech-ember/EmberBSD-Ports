# Origin: EmberBSD (AI-assisted).
DISTNAME= bl-6.1.6
PKGNAME= node-bl-6.1.6
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/bl/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/bl
COMMENT= Common bl JavaScript module
LICENSE= mit
JS_MODULE_NAME= bl
JS_MODULE_DEPENDS+= @types/readable-stream=node-types-readable-stream>=4.0.25:../../devel/node-types-readable-stream
JS_MODULE_DEPENDS+= buffer=node-buffer>=6.0.3:../../devel/node-buffer
JS_MODULE_DEPENDS+= inherits=node-inherits>=2.0.4:../../devel/node-inherits
JS_MODULE_DEPENDS+= readable-stream=node-readable-stream>=4.8.0:../../devel/node-readable-stream

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
