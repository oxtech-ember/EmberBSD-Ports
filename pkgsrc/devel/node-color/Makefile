# Origin: EmberBSD (AI-assisted).
DISTNAME= color-5.0.3
PKGNAME= node-color-5.0.3
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/color/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/color
COMMENT= Common color JavaScript module
LICENSE= mit
JS_MODULE_NAME= color
JS_MODULE_DEPENDS+= color-convert=node-color-convert>=3.1.3:../../devel/node-color-convert
JS_MODULE_DEPENDS+= color-string=node-color-string>=2.1.4:../../devel/node-color-string

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
