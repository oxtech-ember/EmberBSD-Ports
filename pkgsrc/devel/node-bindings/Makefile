# Origin: EmberBSD (AI-assisted).
DISTNAME= bindings-1.5.0
PKGNAME= node-bindings-1.5.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/bindings/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/bindings
COMMENT= Common bindings JavaScript module
LICENSE= mit
JS_MODULE_NAME= bindings
JS_MODULE_DEPENDS+= file-uri-to-path=node-file-uri-to-path>=2.0.0:../../devel/node-file-uri-to-path
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
