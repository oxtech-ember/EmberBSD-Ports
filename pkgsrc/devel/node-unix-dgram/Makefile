# Origin: EmberBSD contributors (AI-assisted).
DISTNAME= unix-dgram-2.0.7
PKGNAME= node-unix-dgram-2.0.7
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/unix-dgram/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://github.com/bnoordhuis/node-unix-dgram
COMMENT= Unix datagram sockets for Node.js
LICENSE= isc

JS_MODULE_NAME= unix-dgram
JS_MODULE_DEPENDS+= bindings=node-bindings>=1.5.0:../../devel/node-bindings
JS_MODULE_DEPENDS+= nan=node-nan>=2.30.0:../../devel/node-nan

JS_NATIVE_ADDON= unix_dgram
JS_NATIVE_SOURCES= src/unix_dgram.cc

.include "../../devel/node-nan/buildlink3.mk"
.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
