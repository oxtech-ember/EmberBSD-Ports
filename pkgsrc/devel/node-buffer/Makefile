# Origin: EmberBSD (AI-assisted).
DISTNAME= buffer-6.0.3
PKGNAME= node-buffer-6.0.3
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/buffer/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/buffer
COMMENT= Common buffer JavaScript module
LICENSE= mit
JS_MODULE_NAME= buffer
JS_MODULE_DEPENDS+= base64-js=node-base64-js>=1.5.1:../../devel/node-base64-js
JS_MODULE_DEPENDS+= ieee754=node-ieee754>=1.2.1:../../devel/node-ieee754

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
