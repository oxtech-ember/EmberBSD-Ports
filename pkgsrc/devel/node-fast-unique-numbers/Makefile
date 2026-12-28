# Origin: EmberBSD (AI-assisted).
DISTNAME= fast-unique-numbers-9.0.27
PKGNAME= node-fast-unique-numbers-9.0.27
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/fast-unique-numbers/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/fast-unique-numbers
COMMENT= Common fast-unique-numbers JavaScript module
LICENSE= mit
JS_MODULE_NAME= fast-unique-numbers
JS_MODULE_DEPENDS+= @babel/runtime=node-babel-runtime>=7.29.7:../../devel/node-babel-runtime
JS_MODULE_DEPENDS+= tslib=node-tslib>=2.9.1:../../devel/node-tslib

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
