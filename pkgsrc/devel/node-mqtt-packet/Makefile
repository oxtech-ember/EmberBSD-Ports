# Origin: EmberBSD (AI-assisted).
DISTNAME= mqtt-packet-9.0.2
PKGNAME= node-mqtt-packet-9.0.2
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/mqtt-packet/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/mqtt-packet
COMMENT= Common mqtt-packet JavaScript module
LICENSE= mit
JS_MODULE_NAME= mqtt-packet
JS_MODULE_DEPENDS+= bl=node-bl>=6.1.6:../../devel/node-bl
JS_MODULE_DEPENDS+= debug=node-debug>=4.4.3:../../devel/node-debug
JS_MODULE_DEPENDS+= process-nextick-args=node-process-nextick-args>=2.0.1:../../devel/node-process-nextick-args

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
