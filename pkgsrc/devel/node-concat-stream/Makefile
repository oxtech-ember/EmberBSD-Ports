# Origin: EmberBSD (AI-assisted).
DISTNAME= concat-stream-2.0.0
PKGNAME= node-concat-stream-2.0.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/concat-stream/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/concat-stream
COMMENT= Common concat-stream JavaScript module
LICENSE= mit
JS_MODULE_NAME= concat-stream
JS_MODULE_DEPENDS+= buffer-from=node-buffer-from>=1.1.2:../../devel/node-buffer-from
JS_MODULE_DEPENDS+= inherits=node-inherits>=2.0.4:../../devel/node-inherits
JS_MODULE_DEPENDS+= readable-stream=node-readable-stream>=4.8.0:../../devel/node-readable-stream
JS_MODULE_DEPENDS+= typedarray=node-typedarray>=0.0.6:../../devel/node-typedarray
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
