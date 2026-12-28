# Origin: EmberBSD (AI-assisted).
DISTNAME= colorspace-1.1.6
PKGNAME= node-so-ric-colorspace-1.1.6
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/@so-ric/colorspace/-/
DIST_SUBDIR= nodejs/node-so-ric-colorspace
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/@so-ric/colorspace
COMMENT= Common @so-ric/colorspace JavaScript module
LICENSE= mit
JS_MODULE_NAME= @so-ric/colorspace
JS_MODULE_DEPENDS+= color=node-color>=5.0.3:../../devel/node-color
JS_MODULE_DEPENDS+= text-hex=node-text-hex>=1.0.0:../../devel/node-text-hex

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
