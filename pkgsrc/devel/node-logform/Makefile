# Origin: EmberBSD (AI-assisted).
DISTNAME= logform-2.7.0
PKGNAME= node-logform-2.7.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/logform/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/logform
COMMENT= Common logform JavaScript module
LICENSE= mit
JS_MODULE_NAME= logform
JS_MODULE_DEPENDS+= @colors/colors=node-colors-colors>=1.6.1:../../devel/node-colors-colors
JS_MODULE_DEPENDS+= @types/triple-beam=node-types-triple-beam>=1.3.5:../../devel/node-types-triple-beam
JS_MODULE_DEPENDS+= fecha=node-fecha>=4.2.3:../../devel/node-fecha
JS_MODULE_DEPENDS+= ms=node-ms>=2.1.3:../../devel/node-ms
JS_MODULE_DEPENDS+= safe-stable-stringify=node-safe-stable-stringify>=3.0.1:../../devel/node-safe-stable-stringify
JS_MODULE_DEPENDS+= triple-beam=node-triple-beam>=1.4.1:../../devel/node-triple-beam
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
