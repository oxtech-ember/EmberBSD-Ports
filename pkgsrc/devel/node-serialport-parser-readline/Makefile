# Origin: EmberBSD (AI-assisted).
DISTNAME= parser-readline-13.0.0
PKGNAME= node-serialport-parser-readline-13.0.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/@serialport/parser-readline/-/
DIST_SUBDIR= nodejs/node-serialport-parser-readline
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/@serialport/parser-readline
COMMENT= Common @serialport/parser-readline JavaScript module
LICENSE= mit
JS_MODULE_NAME= @serialport/parser-readline
JS_MODULE_DEPENDS+= @serialport/parser-delimiter=node-serialport-parser-delimiter>=13.0.0:../../devel/node-serialport-parser-delimiter

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
