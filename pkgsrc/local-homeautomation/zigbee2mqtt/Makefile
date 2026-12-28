# Origin: EmberBSD (AI-assisted).
DISTNAME= zigbee2mqtt-2.14.4
PKGNAME= zigbee2mqtt-2.14.4
CATEGORIES= net
MASTER_SITES= https://registry.npmjs.org/zigbee2mqtt/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/zigbee2mqtt
COMMENT= Zigbee coordinator and MQTT bridge
LICENSE= gnu-gpl-v3
JS_MODULE_NAME= zigbee2mqtt
JS_MODULE_DEPENDS+= ajv=node-ajv>=8.21.0:../../devel/node-ajv
JS_MODULE_DEPENDS+= bind-decorator=node-bind-decorator>=1.0.11:../../devel/node-bind-decorator
JS_MODULE_DEPENDS+= debounce=node-debounce>=4.0.0:../../devel/node-debounce
JS_MODULE_DEPENDS+= fast-deep-equal=node-fast-deep-equal>=3.1.5:../../devel/node-fast-deep-equal
JS_MODULE_DEPENDS+= fflate=node-fflate>=0.8.4:../../devel/node-fflate
JS_MODULE_DEPENDS+= humanize-duration=node-humanize-duration>=3.36.1:../../devel/node-humanize-duration
JS_MODULE_DEPENDS+= js-yaml=node-js-yaml>=5.6.1:../../devel/node-js-yaml
JS_MODULE_DEPENDS+= mqtt=node-mqtt>=5.18.1:../../devel/node-mqtt
JS_MODULE_DEPENDS+= semver=node-semver>=7.8.6:../../devel/node-semver
JS_MODULE_DEPENDS+= srvx=node-srvx>=1.0.11:../../devel/node-srvx
JS_MODULE_DEPENDS+= throttleit=node-throttleit>=3.0.0:../../devel/node-throttleit
JS_MODULE_DEPENDS+= unix-dgram=node-unix-dgram>=2.0.7:../../devel/node-unix-dgram
JS_MODULE_DEPENDS+= winston=node-winston>=3.19.0:../../devel/node-winston
JS_MODULE_DEPENDS+= winston-syslog=node-winston-syslog>=2.7.1:../../devel/node-winston-syslog
JS_MODULE_DEPENDS+= winston-transport=node-winston-transport>=4.9.0:../../devel/node-winston-transport
JS_MODULE_DEPENDS+= ws=node-ws>=8.23.4:../../devel/node-ws
JS_MODULE_DEPENDS+= zigbee-herdsman=node-zigbee-herdsman>=11.4.2:../../devel/node-zigbee-herdsman
JS_MODULE_DEPENDS+= zigbee-herdsman-converters=node-zigbee-herdsman-converters>=26.147.0:../../devel/node-zigbee-herdsman-converters
JS_MODULE_DEPENDS+= zigbee2mqtt-frontend=node-zigbee2mqtt-frontend>=0.9.21:../../devel/node-zigbee2mqtt-frontend
JS_MODULE_DEPENDS+= zigbee2mqtt-windfront=node-zigbee2mqtt-windfront>=2.15.6:../../devel/node-zigbee2mqtt-windfront
JS_MODULE_PATCH_BACKUPS+= package.json.orig
REPLACE_NODEJS+= cli.js
INSTALLATION_DIRS+= bin
post-install:
	${LN} -s ../lib/node_modules/zigbee2mqtt/cli.js ${DESTDIR}${PREFIX}/bin/zigbee2mqtt

GENERATE_PLIST+= ${ECHO} bin/zigbee2mqtt;
.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
