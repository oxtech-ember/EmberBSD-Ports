# Origin: EmberBSD (AI-assisted).
DISTNAME= mqtt-packet-10.0.0
PKGNAME= node-mqtt-packet-10.0.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/mqtt-packet/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/mqtt-packet
COMMENT= Common mqtt-packet JavaScript module
LICENSE= mit
JS_MODULE_NAME= mqtt-packet
JS_MODULE_DEPENDS+= @platformatic/dynamic-buffer=node-platformatic-dynamic-buffer>=0.6.0:../../devel/node-platformatic-dynamic-buffer
JS_MODULE_DEPENDS+= buffer=node-buffer>=6.0.3:../../devel/node-buffer
JS_MODULE_DEPENDS+= debug=node-debug>=4.4.3:../../devel/node-debug
JS_MODULE_DEPENDS+= events=node-events>=3.3.0:../../devel/node-events
JS_MODULE_DEPENDS+= process-nextick-args=node-process-nextick-args>=2.0.1:../../devel/node-process-nextick-args

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
