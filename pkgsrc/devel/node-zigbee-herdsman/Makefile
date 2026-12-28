# Origin: EmberBSD (AI-assisted).
DISTNAME= zigbee-herdsman-11.4.2
PKGNAME= node-zigbee-herdsman-11.4.2
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/zigbee-herdsman/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/zigbee-herdsman
COMMENT= Dynamic buffer for Node.js streams
LICENSE= apache-2.0
JS_MODULE_NAME= zigbee-herdsman
JS_MODULE_DEPENDS+= @date-fns/tz=node-date-fns-tz>=1.5.0:../../devel/node-date-fns-tz
JS_MODULE_DEPENDS+= @serialport/bindings-cpp=node-serialport-bindings-cpp>=13.0.1:../../devel/node-serialport-bindings-cpp
JS_MODULE_DEPENDS+= @serialport/parser-delimiter=node-serialport-parser-delimiter>=13.0.0:../../devel/node-serialport-parser-delimiter
JS_MODULE_DEPENDS+= @serialport/stream=node-serialport-stream>=13.0.0:../../devel/node-serialport-stream
JS_MODULE_DEPENDS+= bonjour-service=node-bonjour-service>=1.4.4:../../devel/node-bonjour-service
JS_MODULE_DEPENDS+= debounce=node-debounce>=4.0.0:../../devel/node-debounce
JS_MODULE_DEPENDS+= fast-deep-equal=node-fast-deep-equal>=3.1.5:../../devel/node-fast-deep-equal
JS_MODULE_DEPENDS+= slip=node-slip>=1.0.2:../../devel/node-slip
JS_MODULE_DEPENDS+= zigbee-on-host=node-zigbee-on-host>=0.3.4:../../devel/node-zigbee-on-host

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
