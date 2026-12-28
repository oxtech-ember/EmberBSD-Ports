# Origin: EmberBSD (AI-assisted).
DISTNAME= ajv-8.21.0
PKGNAME= node-ajv-8.21.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/ajv/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/ajv
COMMENT= Common ajv JavaScript module
LICENSE= mit
JS_MODULE_NAME= ajv
JS_MODULE_DEPENDS+= fast-deep-equal=node-fast-deep-equal>=3.1.5:../../devel/node-fast-deep-equal
JS_MODULE_DEPENDS+= fast-uri=node-fast-uri>=4.2.4:../../devel/node-fast-uri
JS_MODULE_DEPENDS+= json-schema-traverse=node-json-schema-traverse>=1.0.0:../../devel/node-json-schema-traverse
JS_MODULE_DEPENDS+= require-from-string=node-require-from-string>=2.0.2:../../devel/node-require-from-string
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
