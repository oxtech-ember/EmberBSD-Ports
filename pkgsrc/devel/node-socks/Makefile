# Origin: EmberBSD (AI-assisted).
DISTNAME= socks-2.8.11
PKGNAME= node-socks-2.8.11
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/socks/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/socks
COMMENT= Common socks JavaScript module
LICENSE= mit
JS_MODULE_NAME= socks
JS_MODULE_DEPENDS+= ip-address=node-ip-address>=10.7.8:../../devel/node-ip-address
JS_MODULE_DEPENDS+= smart-buffer=node-smart-buffer>=4.2.0:../../devel/node-smart-buffer

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
