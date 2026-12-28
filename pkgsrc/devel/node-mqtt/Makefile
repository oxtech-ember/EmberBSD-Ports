# Origin: EmberBSD (AI-assisted).
DISTNAME= mqtt-5.18.1
PKGNAME= node-mqtt-5.18.1
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/mqtt/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/mqtt
COMMENT= Common mqtt JavaScript module
LICENSE= mit
JS_MODULE_NAME= mqtt
JS_MODULE_DEPENDS+= @types/readable-stream=node-types-readable-stream>=4.0.25:../../devel/node-types-readable-stream
JS_MODULE_DEPENDS+= @types/ws=node-types-ws>=8.18.2:../../devel/node-types-ws
JS_MODULE_DEPENDS+= commist=node-commist>=3.2.0:../../devel/node-commist
JS_MODULE_DEPENDS+= concat-stream=node-concat-stream>=2.0.0:../../devel/node-concat-stream
JS_MODULE_DEPENDS+= debug=node-debug>=4.4.3:../../devel/node-debug
JS_MODULE_DEPENDS+= help-me=node-help-me>=5.0.0:../../devel/node-help-me
JS_MODULE_DEPENDS+= lru-cache=node-lru-cache>=11.6.8:../../devel/node-lru-cache
JS_MODULE_DEPENDS+= minimist=node-minimist>=1.2.8:../../devel/node-minimist
JS_MODULE_DEPENDS+= mqtt-packet=node-mqtt-packet>=10.0.0:../../devel/node-mqtt-packet
JS_MODULE_DEPENDS+= readable-stream=node-readable-stream>=4.8.0:../../devel/node-readable-stream
JS_MODULE_DEPENDS+= rfdc=node-rfdc>=1.4.1:../../devel/node-rfdc
JS_MODULE_DEPENDS+= socks=node-socks>=2.8.11:../../devel/node-socks
JS_MODULE_DEPENDS+= split2=node-split2>=4.2.0:../../devel/node-split2
JS_MODULE_DEPENDS+= worker-timers=node-worker-timers>=8.0.36:../../devel/node-worker-timers
JS_MODULE_DEPENDS+= ws=node-ws>=8.23.4:../../devel/node-ws
JS_MODULE_PATCH_BACKUPS+= package.json.orig
REPLACE_NODEJS+= build/bin/mqtt.d.ts build/bin/mqtt.js build/bin/pub.d.ts build/bin/pub.js build/bin/sub.d.ts build/bin/sub.js

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
