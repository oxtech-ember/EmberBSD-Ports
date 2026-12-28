# Origin: EmberBSD (AI-assisted).
DISTNAME= winston-syslog-2.7.1
PKGNAME= node-winston-syslog-2.7.1
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/winston-syslog/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/winston-syslog
COMMENT= Dynamic buffer for Node.js streams
LICENSE= apache-2.0
JS_MODULE_NAME= winston-syslog
JS_MODULE_DEPENDS+= glossy=node-glossy>=0.1.7:../../devel/node-glossy
JS_MODULE_DEPENDS+= triple-beam=node-triple-beam>=1.4.1:../../devel/node-triple-beam
JS_MODULE_DEPENDS+= unix-dgram=node-unix-dgram>=2.0.7:../../devel/node-unix-dgram
JS_MODULE_DEPENDS+= winston=node-winston>=3.19.0:../../devel/node-winston
JS_MODULE_DEPENDS+= winston-transport=node-winston-transport>=4.9.0:../../devel/node-winston-transport
JS_MODULE_PATCH_BACKUPS+= package.json.orig

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
