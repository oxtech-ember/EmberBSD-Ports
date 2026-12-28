# Origin: EmberBSD (AI-assisted).
DISTNAME= diagnostics-2.0.9
PKGNAME= node-dabh-diagnostics-2.0.9
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/@dabh/diagnostics/-/
DIST_SUBDIR= nodejs/node-dabh-diagnostics
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/@dabh/diagnostics
COMMENT= Common @dabh/diagnostics JavaScript module
LICENSE= mit
JS_MODULE_NAME= @dabh/diagnostics
JS_MODULE_DEPENDS+= @so-ric/colorspace=node-so-ric-colorspace>=1.1.6:../../devel/node-so-ric-colorspace
JS_MODULE_DEPENDS+= enabled=node-enabled>=2.0.0:../../devel/node-enabled
JS_MODULE_DEPENDS+= kuler=node-kuler>=2.0.0:../../devel/node-kuler

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
